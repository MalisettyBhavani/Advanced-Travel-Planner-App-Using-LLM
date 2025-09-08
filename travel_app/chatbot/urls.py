from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),  # Main page
    path('get_distance/', views.get_distance, name='get_distance'), 
    path("get_location_and_weather/",views.get_city_and_weather,name="get_location_and_weather")
]
