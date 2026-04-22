from django.contrib import admin
from .models import (
    CarModel,
    UserCar,
    PartCategory,
    Part,
    UserCarPart,
    ServiceType,
    ServiceRecord,
    ChipTuningOption,
    ExpenseRecord,
    ImprovementOffer,
)


@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ('brand', 'name', 'year', 'engine', 'horsepower', 'torque', 'paint_keyword')
    search_fields = ('brand', 'name', 'engine', 'paint_keyword')
    list_filter = ('brand', 'year')


@admin.register(UserCar)
class UserCarAdmin(admin.ModelAdmin):
    list_display = ('user', 'car_model', 'nickname', 'mileage', 'current_horsepower', 'current_torque', 'created_at')
    search_fields = ('user__username', 'car_model__brand', 'car_model__name', 'nickname', 'vin', 'custom_brand', 'custom_name')
    list_filter = ('created_at',)


@admin.register(PartCategory)
class PartCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price')
    search_fields = ('name', 'description')
    list_filter = ('category',)
    filter_horizontal = ('compatible_models',)


@admin.register(UserCarPart)
class UserCarPartAdmin(admin.ModelAdmin):
    list_display = ('user_car', 'part', 'quantity', 'added_at')
    search_fields = ('user_car__user__username', 'part__name')
    list_filter = ('added_at',)


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'interval_km', 'is_consumable')
    search_fields = ('name',)
    list_filter = ('is_consumable',)


@admin.register(ServiceRecord)
class ServiceRecordAdmin(admin.ModelAdmin):
    list_display = (
        'user_car',
        'service_type',
        'mileage_at_service',
        'parts_cost',
        'labor_cost',
        'is_bonus_service',
        'service_date'
    )
    search_fields = ('user_car__user__username', 'service_type__name')
    list_filter = ('service_type', 'is_bonus_service', 'service_date')


@admin.register(ChipTuningOption)
class ChipTuningOptionAdmin(admin.ModelAdmin):
    list_display = ('car_model', 'name', 'power_gain', 'torque_gain', 'price')
    search_fields = ('car_model__brand', 'car_model__name', 'name')
    list_filter = ('car_model',)


@admin.register(ExpenseRecord)
class ExpenseRecordAdmin(admin.ModelAdmin):
    list_display = ('user_car', 'category', 'amount', 'date')
    search_fields = (
        'user_car__user__username',
        'user_car__car_model__brand',
        'user_car__car_model__name',
        'comment'
    )
    list_filter = ('category', 'date')


@admin.register(ImprovementOffer)
class ImprovementOfferAdmin(admin.ModelAdmin):
    list_display = ('car_model', 'category', 'title', 'price', 'is_active')
    search_fields = ('car_model__brand', 'car_model__name', 'title', 'description')
    list_filter = ('category', 'is_active', 'car_model')