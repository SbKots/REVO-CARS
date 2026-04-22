import json
from collections import defaultdict
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import (
    UserCar,
    Part,
    UserCarPart,
    ServiceRecord,
    ServiceType,
    ExpenseRecord,
    ChipTuningOption,
    ImprovementOffer,
)
from .forms import (
    UserCarForm,
    UserCarEditForm,
    ServiceRecordForm,
    ExpenseRecordForm,
    ChipTuningSelectForm,
    RegisterForm,
    ManualChipTuningForm,
)


def home(request):
    return render(request, 'autoservice/home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('autoservice:garage_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно.')
            return redirect('autoservice:garage_list')
    else:
        form = RegisterForm()

    return render(request, 'autoservice/register.html', {'form': form})


@login_required
def garage_list(request):
    cars = UserCar.objects.filter(user=request.user).select_related('car_model')
    favorites_count = cars.filter(is_favorite=True).count()

    show_favorites = request.GET.get('favorites') == '1'
    if show_favorites:
        cars = cars.filter(is_favorite=True)

    return render(request, 'autoservice/garage_list.html', {
        'cars': cars,
        'favorites_count': favorites_count,
        'show_favorites': show_favorites,
    })

@login_required
def toggle_favorite(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        user_car.is_favorite = not user_car.is_favorite
        user_car.save()

    return redirect('autoservice:garage_list')

@login_required
def add_car(request):
    if request.method == 'POST':
        form = UserCarForm(request.POST, request.FILES)
        if form.is_valid():
            user_car = form.save(commit=False)
            user_car.user = request.user

            # Если пользователь ввел свою машину, car_model можно оставить пустым
            if user_car.custom_horsepower:
                user_car.current_horsepower = user_car.custom_horsepower
            elif user_car.car_model:
                user_car.current_horsepower = user_car.car_model.horsepower

            if user_car.custom_torque:
                user_car.current_torque = user_car.custom_torque
            elif user_car.car_model:
                user_car.current_torque = user_car.car_model.torque

            user_car.save()
            return redirect('autoservice:garage_list')
    else:
        form = UserCarForm()

    return render(request, 'autoservice/add_car.html', {'form': form})


@login_required
def edit_car(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        form = UserCarEditForm(request.POST, request.FILES, instance=user_car)
        if form.is_valid():
            edited_car = form.save(commit=False)

            # Если пользователь руками изменил базовые характеристики — обновим текущие
            if edited_car.custom_horsepower:
                edited_car.current_horsepower = edited_car.custom_horsepower

            if edited_car.custom_torque:
                edited_car.current_torque = edited_car.custom_torque

            edited_car.save()
            messages.success(request, 'Машина успешно обновлена.')
            return redirect('autoservice:car_detail', car_pk=edited_car.pk)
    else:
        form = UserCarEditForm(instance=user_car)

    return render(request, 'autoservice/edit_car.html', {
        'form': form,
        'user_car': user_car,
    })


@login_required
def delete_car(request, pk):
    car = get_object_or_404(UserCar, pk=pk, user=request.user)

    if request.method == 'POST':
        car.delete()
        return redirect('autoservice:garage_list')

    return render(request, 'autoservice/delete_car.html', {'car': car})


@login_required
def car_detail(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    selected_parts = UserCarPart.objects.filter(user_car=user_car).select_related('part')
    service_records = ServiceRecord.objects.filter(user_car=user_car).select_related('service_type')
    expenses = ExpenseRecord.objects.filter(user_car=user_car)
    offers = ImprovementOffer.objects.filter(
        car_model=user_car.car_model,
        is_active=True
    ).order_by('category', 'title')[:5] if user_car.car_model else []

    parts_total = Decimal('0.00')
    for item in selected_parts:
        parts_total += item.part.price * item.quantity

    expenses_total = Decimal('0.00')
    for expense in expenses:
        expenses_total += expense.amount

    service_total = Decimal('0.00')
    for record in service_records:
        service_total += record.parts_cost + record.labor_cost

    total_ownership_cost = expenses_total + service_total
    last_service = service_records.order_by('-service_date', '-id').first()

    return render(request, 'autoservice/car_detail.html', {
        'user_car': user_car,
        'selected_parts_count': selected_parts.count(),
        'service_records_count': service_records.count(),
        'parts_total': parts_total,
        'expenses_total': expenses_total,
        'service_total': service_total,
        'total_ownership_cost': total_ownership_cost,
        'last_service': last_service,
        'offers': offers,
    })


@login_required
def service_recommendations(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if user_car.car_model:
        offers = ImprovementOffer.objects.filter(
            car_model=user_car.car_model,
            is_active=True
        ).order_by('category', 'title')
    else:
        offers = ImprovementOffer.objects.none()

    grouped_offers = {
        'stage1': [],
        'brakes': [],
        'suspension': [],
        'intake_exhaust': [],
        'exterior': [],
    }

    for offer in offers:
        grouped_offers[offer.category].append(offer)

    return render(request, 'autoservice/service_recommendations.html', {
        'user_car': user_car,
        'grouped_offers': grouped_offers,
    })


@login_required
def parts_catalog(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if user_car.car_model:
        parts = Part.objects.filter(compatible_models=user_car.car_model).select_related('category')
    else:
        parts = Part.objects.all().select_related('category')

    return render(request, 'autoservice/parts_catalog.html', {
        'user_car': user_car,
        'parts': parts,
    })


@login_required
def add_part_to_car(request, car_pk, part_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if user_car.car_model:
        part = get_object_or_404(Part, pk=part_pk, compatible_models=user_car.car_model)
    else:
        part = get_object_or_404(Part, pk=part_pk)

    existing_part = UserCarPart.objects.filter(user_car=user_car, part=part).first()

    if existing_part:
        existing_part.quantity += 1
        existing_part.save()
    else:
        UserCarPart.objects.create(user_car=user_car, part=part, quantity=1)

    return redirect('autoservice:selected_parts', car_pk=user_car.pk)

@login_required
def selected_parts(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)
    car_parts = UserCarPart.objects.filter(user_car=user_car).select_related('part', 'part__category')

    total_price = Decimal('0.00')
    for item in car_parts:
        total_price += item.part.price * item.quantity

    return render(request, 'autoservice/selected_parts.html', {
        'user_car': user_car,
        'car_parts': car_parts,
        'total_price': total_price,
    })


@login_required
def remove_part_from_car(request, car_pk, item_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)
    item = get_object_or_404(UserCarPart, pk=item_pk, user_car=user_car)

    if request.method == 'POST':
        item.delete()
        return redirect('autoservice:selected_parts', car_pk=user_car.pk)

    return render(request, 'autoservice/remove_part.html', {
        'user_car': user_car,
        'item': item,
    })


@login_required
def service_list(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)
    records = ServiceRecord.objects.filter(user_car=user_car).select_related('service_type')

    service_statuses = []
    service_types = ServiceType.objects.all()

    for service_type in service_types:
        last_record = ServiceRecord.objects.filter(
            user_car=user_car,
            service_type=service_type
        ).order_by('-mileage_at_service', '-id').first()

        if last_record:
            next_due = last_record.mileage_at_service + service_type.interval_km
            remaining = next_due - user_car.mileage
        else:
            next_due = None
            remaining = None

        service_statuses.append({
            'service_type': service_type,
            'last_record': last_record,
            'next_due': next_due,
            'remaining': remaining,
        })

    consumable_count = ServiceRecord.objects.filter(
        user_car=user_car,
        service_type__is_consumable=True
    ).count()

    next_bonus_number = consumable_count + 1
    will_be_bonus = next_bonus_number % 5 == 0

    return render(request, 'autoservice/service_list.html', {
        'user_car': user_car,
        'records': records,
        'service_statuses': service_statuses,
        'consumable_count': consumable_count,
        'next_bonus_number': next_bonus_number,
        'will_be_bonus': will_be_bonus,
    })


@login_required
def add_service_record(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        form = ServiceRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.user_car = user_car

            if record.service_type.is_consumable:
                consumable_count = ServiceRecord.objects.filter(
                    user_car=user_car,
                    service_type__is_consumable=True
                ).count()

                next_number = consumable_count + 1

                if next_number % 5 == 0:
                    record.labor_cost = 0
                    record.is_bonus_service = True

            record.save()

            if record.mileage_at_service > user_car.mileage:
                user_car.mileage = record.mileage_at_service
                user_car.save()

            return redirect('autoservice:service_list', car_pk=user_car.pk)
    else:
        form = ServiceRecordForm(initial={'mileage_at_service': user_car.mileage})

    return render(request, 'autoservice/add_service_record.html', {
        'user_car': user_car,
        'form': form,
    })


@login_required
def chip_tuning(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    result = None

    # Вариант для машины из базы
    if user_car.car_model:
        form = ChipTuningSelectForm(request.POST or None, car_model=user_car.car_model)
        manual_form = None

        if request.method == 'POST' and form.is_valid():
            option = form.cleaned_data['option']

            stock_power = user_car.display_horsepower()
            stock_torque = user_car.display_torque()

            result = {
                'option_name': option.name,
                'stock_power': stock_power,
                'stock_torque': stock_torque,
                'new_power': stock_power + option.power_gain,
                'new_torque': stock_torque + option.torque_gain,
                'price': option.price,
                'description': option.description,
            }

            if 'apply_chip' in request.POST:
                user_car.current_horsepower = stock_power + option.power_gain
                user_car.current_torque = stock_torque + option.torque_gain
                user_car.applied_chip_tuning = option
                user_car.save()

                messages.success(request, f'Пакет {option.name} применён к машине.')
                return redirect('autoservice:car_detail', car_pk=user_car.pk)

    # Вариант для пользовательской машины
    else:
        form = None
        manual_form = ManualChipTuningForm(request.POST or None)

        if request.method == 'POST' and manual_form.is_valid():
            name = manual_form.cleaned_data['name']
            power_gain = manual_form.cleaned_data['power_gain']
            torque_gain = manual_form.cleaned_data['torque_gain']
            price = manual_form.cleaned_data['price']

            stock_power = user_car.display_horsepower()
            stock_torque = user_car.display_torque()

            result = {
                'option_name': name,
                'stock_power': stock_power,
                'stock_torque': stock_torque,
                'new_power': stock_power + power_gain,
                'new_torque': stock_torque + torque_gain,
                'price': price,
                'description': 'Ручной пользовательский пакет чип-тюнинга',
            }

            if 'apply_chip' in request.POST:
                user_car.current_horsepower = stock_power + power_gain
                user_car.current_torque = stock_torque + torque_gain
                user_car.save()

                messages.success(request, f'Пакет {name} применён к машине.')
                return redirect('autoservice:car_detail', car_pk=user_car.pk)

    return render(request, 'autoservice/chip_tuning.html', {
        'user_car': user_car,
        'form': form,
        'manual_form': manual_form,
        'result': result,
    })


@login_required
def ownership_cost(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    expenses = ExpenseRecord.objects.filter(user_car=user_car)
    services = ServiceRecord.objects.filter(user_car=user_car)

    if date_from:
        expenses = expenses.filter(date__gte=date_from)
        services = services.filter(service_date__gte=date_from)

    if date_to:
        expenses = expenses.filter(date__lte=date_to)
        services = services.filter(service_date__lte=date_to)

    expenses = expenses.order_by('-date', '-id')
    services = services.order_by('-service_date', '-id')

    category_totals = defaultdict(lambda: Decimal('0.00'))

    for expense in expenses:
        category_totals[expense.get_category_display()] += expense.amount

    service_total = Decimal('0.00')
    for record in services:
        service_total += record.parts_cost + record.labor_cost

    category_totals['Сервис'] += service_total

    category_totals_dict = dict(category_totals)
    grand_total = sum(category_totals_dict.values(), Decimal('0.00'))

    chart_labels = list(category_totals_dict.keys())
    chart_values = [float(value) for value in category_totals_dict.values()]

    return render(request, 'autoservice/ownership_cost.html', {
        'user_car': user_car,
        'expenses': expenses,
        'services': services,
        'category_totals': category_totals_dict,
        'grand_total': grand_total,
        'date_from': date_from,
        'date_to': date_to,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
    })


@login_required
def add_expense(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        form = ExpenseRecordForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user_car = user_car
            expense.save()
            return redirect('autoservice:ownership_cost', car_pk=user_car.pk)
    else:
        form = ExpenseRecordForm()

    return render(request, 'autoservice/add_expense.html', {
        'user_car': user_car,
        'form': form,
    })


@login_required
def car_3d_view(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        new_color = request.POST.get('current_color', '').strip()

        if new_color.startswith('#') and len(new_color) == 7:
            user_car.current_color = new_color
            user_car.save()
            return redirect('autoservice:car_3d_view', car_pk=user_car.pk)

    model_file = user_car.display_model_3d()
    model_url = model_file.url if model_file else ''

    saved_color = user_car.current_color if user_car.current_color.startswith('#') else '#ffffff'
    paint_keyword = user_car.display_paint_keyword() or ''

    return render(request, 'autoservice/car_3d_view.html', {
        'user_car': user_car,
        'model_url': model_url,
        'saved_color': saved_color,
        'paint_keyword': paint_keyword,
    })

@login_required
def add_multiple_expenses(request, car_pk):
    user_car = get_object_or_404(UserCar, pk=car_pk, user=request.user)

    if request.method == 'POST':
        categories = request.POST.getlist('category')
        amounts = request.POST.getlist('amount')
        dates = request.POST.getlist('date')
        comments = request.POST.getlist('comment')

        created_count = 0

        for category, amount, date, comment in zip(categories, amounts, dates, comments):
            category = (category or '').strip()
            amount = (amount or '').strip()
            date = (date or '').strip()
            comment = (comment or '').strip()

            if not category or not amount or not date:
                continue

            ExpenseRecord.objects.create(
                user_car=user_car,
                category=category,
                amount=amount,
                date=date,
                comment=comment,
            )
            created_count += 1

        if created_count > 0:
            messages.success(request, f'Добавлено расходов: {created_count}')
        else:
            messages.warning(request, 'Не удалось добавить расходы. Проверь заполнение полей.')

        return redirect('autoservice:ownership_cost', car_pk=user_car.pk)

    return render(request, 'autoservice/add_multiple_expenses.html', {
        'user_car': user_car,
        'category_choices': ExpenseRecord.CATEGORY_CHOICES,
    })