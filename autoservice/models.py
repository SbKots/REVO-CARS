from django.db import models
from django.contrib.auth.models import User


class CarModel(models.Model):
    brand = models.CharField(max_length=100, verbose_name="Марка")
    name = models.CharField(max_length=100, verbose_name="Модель")
    year = models.PositiveIntegerField(verbose_name="Год выпуска")
    engine = models.CharField(max_length=100, verbose_name="Двигатель")
    horsepower = models.PositiveIntegerField(verbose_name="Мощность, л.с.")
    torque = models.PositiveIntegerField(default=0, verbose_name="Крутящий момент, Нм")
    color = models.CharField(max_length=50, verbose_name="Цвет по умолчанию", blank=True)
    image = models.ImageField(upload_to='cars/', blank=True, null=True, verbose_name="Фото")
    model_3d = models.FileField(upload_to='car_3d_models/', blank=True, null=True, verbose_name="3D модель")
    paint_keyword = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Ключевое слово кузова/материала"
    )

    def __str__(self):
        return f"{self.brand} {self.name} ({self.year})"

    class Meta:
        verbose_name = "Модель автомобиля"
        verbose_name_plural = "Модели автомобилей"


class UserCar(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cars', verbose_name="Пользователь")

    is_favorite = models.BooleanField(default=False, verbose_name="В избранном")
    
    car_model = models.ForeignKey(
        CarModel,
        on_delete=models.SET_NULL,
        related_name='user_cars',
        verbose_name="Модель авто",
        null=True,
        blank=True
    )

    nickname = models.CharField(max_length=100, blank=True, verbose_name="Название в гараже")
    vin = models.CharField(max_length=50, blank=True, verbose_name="VIN")
    mileage = models.PositiveIntegerField(default=0, verbose_name="Пробег")
    current_color = models.CharField(max_length=50, blank=True, verbose_name="Текущий цвет")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    # Пользовательские данные машины
    custom_brand = models.CharField(max_length=100, blank=True, verbose_name="Своя марка")
    custom_name = models.CharField(max_length=100, blank=True, verbose_name="Своя модель")
    custom_year = models.PositiveIntegerField(null=True, blank=True, verbose_name="Свой год выпуска")
    custom_engine = models.CharField(max_length=100, blank=True, verbose_name="Свой двигатель")
    custom_horsepower = models.PositiveIntegerField(null=True, blank=True, verbose_name="Своя мощность, л.с.")
    custom_torque = models.PositiveIntegerField(null=True, blank=True, verbose_name="Свой крутящий момент, Нм")
    custom_image = models.ImageField(upload_to='user_cars/', blank=True, null=True, verbose_name="Свое фото")
    custom_model_3d = models.FileField(upload_to='user_car_3d_models/', blank=True, null=True, verbose_name="Своя 3D модель")
    custom_paint_keyword = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Свое ключевое слово кузова/материала"
    )

    # Текущие характеристики после чип-тюнинга
    current_horsepower = models.PositiveIntegerField(default=0, verbose_name="Текущая мощность, л.с.")
    current_torque = models.PositiveIntegerField(default=0, verbose_name="Текущий крутящий момент, Нм.")

    applied_chip_tuning = models.ForeignKey(
        'ChipTuningOption',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applied_to_cars',
        verbose_name="Примененный пакет чип-тюнинга"
    )

    def __str__(self):
        if self.nickname:
            return f"{self.nickname} - {self.display_title()}"
        return f"{self.user.username} - {self.display_title()}"

    def display_brand(self):
        if self.custom_brand:
            return self.custom_brand
        if self.car_model:
            return self.car_model.brand
        return ""

    def display_name(self):
        if self.custom_name:
            return self.custom_name
        if self.car_model:
            return self.car_model.name
        return ""

    def display_title(self):
        return f"{self.display_brand()} {self.display_name()}".strip()

    def display_year(self):
        if self.custom_year:
            return self.custom_year
        if self.car_model:
            return self.car_model.year
        return ""

    def display_engine(self):
        if self.custom_engine:
            return self.custom_engine
        if self.car_model:
            return self.car_model.engine
        return ""

    def display_horsepower(self):
        if self.current_horsepower:
            return self.current_horsepower
        if self.custom_horsepower:
            return self.custom_horsepower
        if self.car_model:
            return self.car_model.horsepower
        return 0

    def display_torque(self):
        if self.current_torque:
            return self.current_torque
        if self.custom_torque:
            return self.custom_torque
        if self.car_model:
            return self.car_model.torque
        return 0

    def display_image(self):
        if self.custom_image:
            return self.custom_image
        if self.car_model and self.car_model.image:
            return self.car_model.image
        return None

    def display_model_3d(self):
        if self.custom_model_3d:
            return self.custom_model_3d
        if self.car_model and self.car_model.model_3d:
            return self.car_model.model_3d
        return None

    def display_paint_keyword(self):
        if self.custom_paint_keyword:
            return self.custom_paint_keyword
        if self.car_model:
            return self.car_model.paint_keyword
        return ""

    def save(self, *args, **kwargs):
        if not self.current_horsepower:
            if self.custom_horsepower:
                self.current_horsepower = self.custom_horsepower
            elif self.car_model:
                self.current_horsepower = self.car_model.horsepower

        if not self.current_torque:
            if self.custom_torque:
                self.current_torque = self.custom_torque
            elif self.car_model:
                self.current_torque = self.car_model.torque

        if not self.current_color:
            if self.car_model and self.car_model.color:
                self.current_color = self.car_model.color

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Автомобиль пользователя"
        verbose_name_plural = "Автомобили пользователей"


class PartCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория запчастей"
        verbose_name_plural = "Категории запчастей"


class Part(models.Model):
    category = models.ForeignKey(
        PartCategory,
        on_delete=models.CASCADE,
        related_name='parts',
        verbose_name="Категория"
    )
    name = models.CharField(max_length=150, verbose_name="Название запчасти")
    description = models.TextField(blank=True, verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    compatible_models = models.ManyToManyField(
        CarModel,
        related_name='parts',
        verbose_name="Совместимые модели",
        blank=True
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Запчасть"
        verbose_name_plural = "Запчасти"


class UserCarPart(models.Model):
    user_car = models.ForeignKey(
        UserCar,
        on_delete=models.CASCADE,
        related_name='selected_parts',
        verbose_name="Автомобиль пользователя"
    )
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='user_car_parts',
        verbose_name="Запчасть"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    def __str__(self):
        return f"{self.user_car} - {self.part}"

    class Meta:
        verbose_name = "Выбранная запчасть"
        verbose_name_plural = "Выбранные запчасти"


class ServiceType(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название обслуживания")
    interval_km = models.PositiveIntegerField(default=10000, verbose_name="Интервал замены, км")
    is_consumable = models.BooleanField(default=True, verbose_name="Это расходник")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Тип обслуживания"
        verbose_name_plural = "Типы обслуживания"


class ServiceRecord(models.Model):
    user_car = models.ForeignKey(
        UserCar,
        on_delete=models.CASCADE,
        related_name='service_records',
        verbose_name="Автомобиль пользователя"
    )
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name="Тип обслуживания"
    )
    mileage_at_service = models.PositiveIntegerField(verbose_name="Пробег на момент обслуживания")
    parts_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Стоимость расходников")
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Стоимость работы")
    is_bonus_service = models.BooleanField(default=False, verbose_name="Бонусное обслуживание")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    service_date = models.DateField(auto_now_add=True, verbose_name="Дата обслуживания")

    def total_cost(self):
        return self.parts_cost + self.labor_cost

    def next_service_mileage(self):
        return self.mileage_at_service + self.service_type.interval_km

    def __str__(self):
        return f"{self.user_car} - {self.service_type}"

    class Meta:
        verbose_name = "Запись обслуживания"
        verbose_name_plural = "Записи обслуживания"
        ordering = ['-service_date', '-id']


class ChipTuningOption(models.Model):
    car_model = models.ForeignKey(
        CarModel,
        on_delete=models.CASCADE,
        related_name='chip_options',
        verbose_name="Модель автомобиля"
    )
    name = models.CharField(max_length=100, verbose_name="Название пакета")
    power_gain = models.PositiveIntegerField(verbose_name="Прирост мощности, л.с.")
    torque_gain = models.PositiveIntegerField(verbose_name="Прирост момента, Нм")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    description = models.TextField(blank=True, verbose_name="Описание")

    def __str__(self):
        return f"{self.car_model} - {self.name}"

    class Meta:
        verbose_name = "Пакет чип-тюнинга"
        verbose_name_plural = "Пакеты чип-тюнинга"


class ExpenseRecord(models.Model):
    CATEGORY_CHOICES = [
        ('fuel', 'Топливо'),
        ('insurance', 'Страховка'),
        ('tax', 'Налог'),
        ('tuning', 'Тюнинг'),
        ('parts', 'Запчасти'),
        ('other', 'Прочее'),
    ]

    user_car = models.ForeignKey(
        UserCar,
        on_delete=models.CASCADE,
        related_name='expenses',
        verbose_name="Автомобиль пользователя"
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name="Категория")
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Сумма")
    date = models.DateField(verbose_name="Дата")
    comment = models.CharField(max_length=255, blank=True, verbose_name="Комментарий")

    def __str__(self):
        return f"{self.user_car} - {self.get_category_display()} - {self.amount}"

    class Meta:
        verbose_name = "Расход"
        verbose_name_plural = "Расходы"
        ordering = ['-date', '-id']


class ImprovementOffer(models.Model):
    CATEGORY_CHOICES = [
        ('stage1', 'Stage 1'),
        ('brakes', 'Тормоза'),
        ('suspension', 'Подвеска'),
        ('intake_exhaust', 'Впуск/выпуск'),
        ('exterior', 'Внешний тюнинг'),
    ]

    car_model = models.ForeignKey(
        CarModel,
        on_delete=models.CASCADE,
        related_name='offers',
        verbose_name="Модель автомобиля"
    )
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        verbose_name="Категория"
    )
    title = models.CharField(max_length=150, verbose_name="Название предложения")
    description = models.TextField(verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    def __str__(self):
        return f"{self.car_model} - {self.title}"

    class Meta:
        verbose_name = "Рекомендация сервиса"
        verbose_name_plural = "Рекомендации сервиса"