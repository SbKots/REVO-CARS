from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'autoservice'

urlpatterns = [
    path('', views.home, name='home'),

    path('login/', LoginView.as_view(template_name='autoservice/login.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),

    path('garage/', views.garage_list, name='garage_list'),
    path('garage/add/', views.add_car, name='add_car'),
    path('garage/<int:car_pk>/edit/', views.edit_car, name='edit_car'),
    path('garage/delete/<int:pk>/', views.delete_car, name='delete_car'),
    path('garage/<int:car_pk>/toggle-favorite/', views.toggle_favorite, name='toggle_favorite'),

    path('garage/<int:car_pk>/', views.car_detail, name='car_detail'),
    path('garage/<int:car_pk>/recommendations/', views.service_recommendations, name='service_recommendations'),

    path('garage/<int:car_pk>/parts/', views.parts_catalog, name='parts_catalog'),
    path('garage/<int:car_pk>/parts/add/<int:part_pk>/', views.add_part_to_car, name='add_part_to_car'),
    path('garage/<int:car_pk>/selected-parts/', views.selected_parts, name='selected_parts'),
    path('garage/<int:car_pk>/selected-parts/remove/<int:item_pk>/', views.remove_part_from_car, name='remove_part_from_car'),

    path('garage/<int:car_pk>/service/', views.service_list, name='service_list'),
    path('garage/<int:car_pk>/service/add/', views.add_service_record, name='add_service_record'),

    path('garage/<int:car_pk>/chip-tuning/', views.chip_tuning, name='chip_tuning'),
    path('garage/<int:car_pk>/ownership-cost/', views.ownership_cost, name='ownership_cost'),
    path('garage/<int:car_pk>/ownership-cost/add/', views.add_expense, name='add_expense'),

    path('garage/<int:car_pk>/3d/', views.car_3d_view, name='car_3d_view'),
    path('garage/<int:car_pk>/ownership-cost/add-multiple/', views.add_multiple_expenses, name='add_multiple_expenses'),
]