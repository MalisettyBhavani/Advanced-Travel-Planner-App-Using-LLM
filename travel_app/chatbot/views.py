from django.shortcuts import render
from django.http import JsonResponse
import requests
from geopy.distance import geodesic
import json
import matplotlib
import matplotlib.pyplot as plt, mpld3
from datetime import datetime, timezone, timedelta
import pytz
import mpld3
from mpld3 import plugins
import requests
import googlemaps
from timezonefinder import TimezoneFinder
from transformers import pipeline
from langchain_openai import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage

DISTANCE_MATRIX_API_KEY = "<<distance matrix api key>>"
TOMORROW_WEATHER_API_KEY = "<<tomorrow weather api key>>"
OPENAI_API_KEY = "<<open api key>>"
gmaps = googlemaps.Client(key=DISTANCE_MATRIX_API_KEY)
tf = TimezoneFinder()


def index(request):
    return render(request, 'chatbot/index.html')  

def get_distance(request):
    # Get source and destination from request
    source = request.GET.get('origins')
    destination = request.GET.get('destinations')
    date_of_journey = request.GET.get('traveldate')
    time_of_journey  = request.GET.get('time')
    try:
        departure_time = datetime.strptime(f"{date_of_journey} {time_of_journey}", "%Y-%m-%d %H:%M")
    except ValueError:
        return JsonResponse({"error": "Invalid date or time format. Expected format: YYYY-MM-DD HH:MM."}, status=400)

    try:
        geocode_result = gmaps.geocode(source)
        if not geocode_result:
            return JsonResponse({"error": "Invalid source location."}, status=400)

        source_location = geocode_result[0]['geometry']['location']
        source_lat = source_location['lat']
        source_lng = source_location['lng']
        timezone_result = tf.timezone_at(lat=source_lat, lng=source_lng)

        if not timezone_result:
            return JsonResponse({"error": "Could not determine timezone for the source location."}, status=500)

        local_timezone = pytz.timezone(timezone_result)
    except Exception as e:
        return JsonResponse({"error": f"Failed to fetch timezone for source: {str(e)}"}, status=500)

    # Localize departure time to the source timezone
    departure_time = local_timezone.localize(departure_time)

    # Convert to UTC for Google Maps API
    departure_time_utc = departure_time.astimezone(pytz.utc)

    # Ensure departure time is not in the past
    current_time_utc = datetime.now(pytz.utc)
    if departure_time_utc < current_time_utc:
            return JsonResponse({"error": "Departure time cannot be in the past."}, status=400)


    # Get directions from the Google Maps API
    try:
        directions = gmaps.directions(source, destination, mode="driving", departure_time=int(departure_time_utc.timestamp()))
        if not directions:
            return JsonResponse({"error": "No route found between the source and destination."}, status=404)
    except googlemaps.exceptions.ApiError as e:
        return JsonResponse({"error": f"Google Maps API error: {str(e)}"}, status=500)
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error while fetching directions: {str(e)}"}, status=500)

    cities = {}
    data = {}
    source_lat = directions[0]['legs'][0]['start_location']['lat']
    source_lng = directions[0]['legs'][0]['start_location']['lng']
    source_time_zone = tf.timezone_at(lat=source_lat, lng=source_lng)
    source_timezone = pytz.timezone(source_time_zone)

    travel_time_seconds = directions[0]["legs"][0]["duration"]["value"] 
    departure_time = datetime.strptime(f"{date_of_journey} {time_of_journey}", "%Y-%m-%d %H:%M")
    estimated_arrival = departure_time + timedelta(seconds=travel_time_seconds)
    estimated_arrival = estimated_arrival.strftime("%Y-%m-%d %H:%M:%S")
    arrival_time_of_curr_city = source_timezone.localize(departure_time)
    previous_time_zone = source_time_zone
    

    for leg in directions[0]['legs']:
        for step in leg['steps']:
            lat, lng = step['end_location']['lat'], step['end_location']['lng']
            reverse_geocode = gmaps.reverse_geocode((lat, lng))
            city = None
            duration_to_city_in_min = round(step["duration"]["value"]/60,1)

            for component in reverse_geocode[0].get('address_components', []):
                complete_address = reverse_geocode[1].get("formatted_address")

                if "locality" in component.get('types', []):
                    city = component.get('long_name')
                    if city!=None and city not in cities.keys():
                        cities[city] = {
                            "address": complete_address,
                            "time_in_minutes": duration_to_city_in_min,
                        }
                        arrival_time_of_curr_city+= (timedelta(minutes=duration_to_city_in_min))
                        timezone_result = tf.timezone_at(lat=lat, lng=lng)                        
                        city_timezone = pytz.timezone(timezone_result)

                        local_arrival_time = arrival_time_of_curr_city.astimezone(city_timezone)
                        formatted_arrival_time = local_arrival_time.strftime("%Y-%m-%d %H:%M:%S")
                        cities[city]["arrival_time"] = formatted_arrival_time

                        # Check for time zone change
                        if previous_time_zone and previous_time_zone != timezone_result:
                            cities[city]["time_zone_changed"] = True
                            cities[city]["new_time_zone"] = timezone_result
                        else:
                            cities[city]["time_zone_changed"] = False
                            cities[city]["new_time_zone"] = timezone_result

                        previous_time_zone = timezone_result 

    print("cities in between :",cities.keys())
    data["destination_addresses"] = directions[0]["legs"][0]["start_address"]
    data["origin_addresses"] =  directions[0]["legs"][0]["end_address"]
    data["distance_in_kms"] = float((directions[0]["legs"][0]["distance"]["text"]).split()[0])*1.609344
    data["distance_in_miles"] = directions[0]["legs"][0]["distance"]["text"]
    data["duration"] =  directions[0]["legs"][0]["duration"]["text"]
    data["cities"] = cities
    data["estimated_arrival_time"] = estimated_arrival
    return JsonResponse(data)

def get_city_and_weather(request):
    print(request.GET)
    latitude = request.GET.get('latitude')
    longitude = request.GET.get('longitude')
    location = (latitude, longitude)
    city_address = request.GET.get("complete_address")
    
    city_on_route = False
    local_arrival_time = None
    timezone = None
    is_point_on_route = None
    address = None
    res = None
    click_location_in_s_and_d = False

    if city_address:
        ## this condition is for cities on route(explicit)
        geocode_result = gmaps.geocode(city_address)
        location = geocode_result[0]["geometry"]["location"]
        latitude, longitude = location["lat"], location["lng"]
        city_on_route = True
        local_arrival_time = request.GET.get("arrival_time")
        timezone_result = tf.timezone_at(lat=latitude, lng=longitude)
        timezone = pytz.timezone(timezone_result)
        is_point_on_route = f"The place {city_address} is on the route, and you will reach it by {local_arrival_time}. Here is the weather chart."
        address = location       

    # Step 2: If latitude and longitude exist, fetch city details
    if latitude and longitude:
        city = gmaps.reverse_geocode((latitude, longitude))
        place = city[0].get("formatted_address")
        address = place

    # Step 3: Fetch request details for route
    source = request.GET.get('origins')
    destination = request.GET.get('destinations')
    date_of_journey = request.GET.get('traveldate')
    time_of_journey = request.GET.get("time")
    print(request.GET)
    # Step 4: Check if clicked location is between source and destination
    if source or city_address:
        if source:
            click_location_in_s_and_d = True
            directions_result = gmaps.directions(source, destination)
            route_polyline = directions_result[0]["overview_polyline"]["points"]
            route_points = googlemaps.convert.decode_polyline(route_polyline)
            res = any(geodesic((latitude, longitude), (point["lat"], point["lng"])).km <= 5 for point in route_points)
        if res:
            is_point_on_route = f"The place {place} is on the route, and here is the weather information."
            
            if local_arrival_time is None:
                city_on_route = True
                geocode_result = gmaps.geocode(source)
                city_address = place
                source_location = geocode_result[0]['geometry']['location']
                source_lat = source_location['lat']
                source_lng = source_location['lng']
                timezone_result = tf.timezone_at(lat=source_lat, lng=source_lng)
                source_timezone = pytz.timezone(timezone_result)
                departure_time_2 = datetime.strptime(f"{date_of_journey} {time_of_journey}", "%Y-%m-%d %H:%M")
                departure_time_2 = source_timezone.localize(departure_time_2)
                print(departure_time_2)
                clicked_location = (float(latitude), float(longitude))
                directions_result = gmaps.directions(
                    source,
                    f"{latitude},{longitude}",
                    mode="driving",
                    departure_time=int(departure_time_2.timestamp())
                )
                print(directions_result)
                travel_duration_seconds = directions_result[0]["legs"][0]["duration"]["value"]  # Total duration in seconds
                end_location = directions_result[0]["legs"][0]["end_location"]
                end_lat, end_lng = end_location["lat"], end_location["lng"]
                destination_timezone_name = tf.timezone_at(lat=end_lat, lng=end_lng)
                destination_timezone = pytz.timezone(destination_timezone_name)
                arrival_time_utc = departure_time_2 + timedelta(seconds=travel_duration_seconds)
                l_a_t= arrival_time_utc.astimezone(destination_timezone)
                print(directions_result)
                timezone = destination_timezone
                print(l_a_t)
                local_arrival_time = l_a_t
        else:
            is_point_on_route = f"The place {place} is not on the route and here is the weather information"
    else:
        is_point_on_route = f"The place is  {place} and here is the weather information for today and tomorrow"

    # Step 5: Fetch weather information
    url = f"https://api.tomorrow.io/v4/weather/forecast?location={latitude},{longitude}&apikey={TOMORROW_WEATHER_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()

        # Pass all necessary data to plot_weather
        fig,weather_data = plot_weather(city_address,
            data,
            date_of_journey,
            timezone,
            city_on_route,
            local_arrival_time,
            latitude,
            longitude,
            place
        )
        weather_res = llm_response(weather_data,address,local_arrival_time,click_location_in_s_and_d)
        return JsonResponse({"message": is_point_on_route, "output": json.dumps(fig),"weather_response":weather_res})

def llm_response(weather_data, address,local_arrival_time,click_location_in_s_and_d):
    # Initialize the ChatOpenAI LLM
    llm = ChatOpenAI(
        model="gpt-4",  # Specify the chat model
        temperature=0.7,  # Adjust the creativity level
        max_tokens=700,  # Limit the response length
        openai_api_key=OPENAI_API_KEY
    )
    if local_arrival_time is None and not click_location_in_s_and_d:
        scenario = (
            f"The form does not contain specific details. The weather data for the location '{address}' "
            f"includes generic weather information for the next day."
        )
        # Prompt specific to this case
        prompt = (
            f"You are an assistant designed to analyze and summarize weather information.\n\n"
            f"Scenario: {scenario}\n\n"
            f"Weather Data: {weather_data}\n\n"
            f"Task:\n"
            f"1. Summarize the weather trends for the current and next day at this location.\n"
            f"2. Keep the summary concise and within 500 to 700 words."
        )

    elif local_arrival_time is not None:
        scenario = (
            f"The city '{address}' is on the route. The local arrival time to this place is {local_arrival_time}. "
            f"The weather data includes details from 2 hours before to 5 hours after the expected arrival time. "
            f"Provide a clear summary of the weather conditions at the exact arrival time ({local_arrival_time}) and highlight "
            f"any important weather trends or events within the surrounding time window. Additionally, give an overall summary of the weather "
            f"for the entire day at this location."
        )
        # Prompt specific to this case
        prompt = (
            f"You are an assistant designed to analyze and summarize weather information.\n\n"
            f"Scenario: {scenario}\n\n"
            f"Weather Data: {weather_data}\n\n"
            f"Task:\n"
            f"1. Summarize the weather conditions at the exact arrival time ({local_arrival_time}).\n"
            f"2. Highlight any significant weather trends or events within the time window from 2 hours before to 5 hours after the arrival time.\n"
            f"3. Provide an overall summary of the weather for the entire day at this location.\n"
            f"4. Provide actionable insights, such as precautions for extreme conditions or travel recommendations, when applicable.\n"
            f"5. Keep the summary concise and within 500 to 700 words."
        )

    elif local_arrival_time is None and click_location_in_s_and_d:
        scenario = (
            f"The city '{address}' is not on the route, but the weather data provides information for an entire day "
            f"at this location. Focus on the key weather highlights for the entire day."
        )
        # Prompt specific to this case
        prompt = (
            f"You are an assistant designed to analyze and summarize weather information.\n\n"
            f"Scenario: {scenario}\n\n"
            f"Weather Data: {weather_data}\n\n"
            f"Task:\n"
            f"1. Summarize the key weather highlights for the entire day.\n"
            f"2. Provide actionable insights, such as precautions for extreme conditions or travel recommendations, when applicable.\n"
            f"3. Keep the summary concise and within 500 to 700 words."
        )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        summary = response.content
        return summary
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        return None
    
def plot_weather(city_address,data,date_of_travel,city_timezone,city_on_route,local_arrival_time, latitude, longitude,place):
        fig_json = None
        matplotlib.use('agg')
        Weather_data = {}
        if city_on_route:
            if isinstance(local_arrival_time, str):
                local_arrival_time = datetime.strptime(local_arrival_time, '%Y-%m-%d %H:%M:%S')
            if local_arrival_time.tzinfo is None:
                local_arrival_time = city_timezone.localize(local_arrival_time)

            # Parse the weather data from JSON
            s1 = json.dumps(data)
            d2 = json.loads(s1)

            # Initialize lists to store weather data
            date_time = []
            temperature = []
            humidity = []
            windspeed = []

            # Define the start and end time range
            start_time = local_arrival_time - timedelta(hours=2)
            end_time = local_arrival_time + timedelta(hours=5)

            # Iterate over hourly weather entries in the data
            for entry in d2["timelines"]["hourly"]:
                # Convert entry time to UTC and then to local timezone
                entry_time_utc = datetime.strptime(entry["time"], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
                entry_time_local = entry_time_utc.astimezone(city_timezone)

                # Check if the entry time falls within the defined range
                if start_time <= entry_time_local <= end_time:
                    # Append weather data to the respective lists
                    date_time.append(entry_time_local.strftime('%Y-%m-%d %H:%M:%S'))
                    temperature.append(entry["values"]["temperature"])
                    humidity.append(entry["values"]["humidity"])
                    windspeed.append(entry["values"]["windSpeed"])
                    Weather_data[entry_time_local.strftime('%Y-%m-%d %H:%M:%S')] = {
                    "temperature": entry["values"]["temperature"],
                    "humidity": entry["values"]["humidity"],
                    "wind_speed": entry["values"]["windSpeed"]
                }

            fig, ax = plt.subplots(figsize=(10, 10))
            line_1 = ax.plot(date_time,temperature,marker='s', color='blue', label="Temperature (°F)")
            line_2 = ax.plot(date_time,humidity,marker='s', color='red', label="Humidity (%)")
            line_3 = ax.plot(date_time,windspeed,marker='s', color='green', label="Wind Speed (km/h)")


            plt.xlabel("Date Time")
            plt.ylabel("Weather Metrics")
            plt.title(f"Weather for {city_address}")

            fig=plt.gcf()
            plugins.clear(fig)

            tooltip_1 = plugins.PointLabelTooltip(
                line_1[0],
                labels=[
                    f"{dt} | Temperature: {temp}°F"
                    for dt, temp in zip(date_time, temperature)
                ]
            )
            tooltip_2 = plugins.PointLabelTooltip(
                line_2[0],
                labels=[
                    f"{dt} | Humidity: {humid}%"
                    for dt, humid in zip(date_time, humidity)
                ]
            )
            tooltip_3 = plugins.PointLabelTooltip(
                line_3[0],
                labels=[
                    f"{dt} | Windspeed: {ws} km/h"
                    for dt, ws in zip(date_time, windspeed)
                ]
            )

            plugins.connect(fig, tooltip_1, plugins.Reset(), plugins.BoxZoom(), plugins.Zoom())
            plugins.connect(fig,tooltip_2,plugins.Reset(), plugins.BoxZoom(),plugins.Zoom())
            plugins.connect(fig,tooltip_3,plugins.Reset(), plugins.BoxZoom(),plugins.Zoom())
            fig_json = mpld3.fig_to_dict(fig)
        else:
            # Handle case where date_of_travel is None
            if not date_of_travel:
                current_datetime = datetime.now()

                # Determine the timezone of the place
                timezone_result = tf.timezone_at(lat=float(latitude), lng=float(longitude))
                if timezone_result:
                    local_timezone = pytz.timezone(timezone_result)
                    current_datetime = current_datetime.astimezone(local_timezone)
                else:
                    local_timezone = timezone.utc

                # Set date_of_travel to the next day
                current_date = current_datetime.date()
                next_day = (current_datetime + timedelta(days=1)).date()
                date_range = [current_date, next_day]
            else:
                # Parse the date_of_travel from the request
                date_of_travel = datetime.strptime(date_of_travel, '%Y-%m-%d').date()
                timezone_result = tf.timezone_at(lat=float(latitude), lng=float(longitude))
                local_timezone = pytz.timezone(timezone_result) if timezone_result else timezone.utc
                date_range = [date_of_travel]

            # Parse the weather data from JSON
            s1 = json.dumps(data)
            d2 = json.loads(s1)

            date_time = []
            temperature = []
            humidity = []
            windspeed = []

            # Iterate over hourly weather entries in the data
            for i in d2["timelines"]["hourly"]:
                date_time_obj = i.get("time")
                time_obj = datetime.strptime(date_time_obj, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
                local_time_obj = time_obj.astimezone(local_timezone)  # Convert to the local timezone
                date = local_time_obj.date()


                if date in date_range:
                    weather_temperature = i.get("values").get("temperature")
                    weather_humidity = i.get("values").get("humidity")
                    weather_wind_speed = i.get("values").get("windSpeed")
                    temperature.append(weather_temperature)
                    windspeed.append(weather_wind_speed)
                    humidity.append(weather_humidity)
                    date_time.append(local_time_obj)  
                    Weather_data[local_time_obj] = {
                    "temperature": weather_temperature,
                    "humidity": weather_humidity,
                    "wind_speed": weather_wind_speed
                    }

            # Check if we have data for plotting
            if not date_time:
                print("No data available for the selected date.")
                return None


            fig, ax = plt.subplots(figsize=(10, 10))
            line_1 = ax.plot(date_time,temperature,marker='s')
            line_2 = ax.plot(date_time,humidity,marker='s')
            line_3 = ax.plot(date_time,windspeed,marker='s')


            plt.xlabel("Date Time")
            plt.ylabel("Weather Metrics")
            plt.title(f"Weather for {place}")
            fig=plt.gcf()
            plugins.clear(fig)
            # for dt, temp in zip(date_time, temperature):
            #     utc_time = dt.astimezone(timezone.utc)
            #     # print(f"Local: {dt.isoformat()}, UTC: {utc_time.isoformat()}, Temperature: {temp}")


            tooltip_1 = plugins.PointLabelTooltip(
                line_1[0],
                labels=[
                    f"Local: {dt.strftime('%Y-%m-%d %H:%M:%S %Z')} | UTC: {dt.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S %Z')} | Temp: {temp}°F"
                    for dt, temp in zip(date_time, temperature)
                ]
            )
            tooltip_2 = plugins.PointLabelTooltip(
                line_2[0],
                labels=[
                    f"Local: {dt.strftime('%Y-%m-%d %H:%M:%S %Z')} | UTC: {dt.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S %Z')} | Humidity: {humid}%"
                    for dt, humid in zip(date_time, humidity)
                ]
            )
            tooltip_3 = plugins.PointLabelTooltip(
                line_3[0],
                labels=[
                    f"Local: {dt.strftime('%Y-%m-%d %H:%M:%S %Z')} | UTC: {dt.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S %Z')} | Wind: {ws} km/h"
                    for dt, ws in zip(date_time, windspeed)
                ]
            )


            plugins.connect(fig, tooltip_1, plugins.Reset(), plugins.BoxZoom(), plugins.Zoom())
            plugins.connect(fig,tooltip_2,plugins.Reset(), plugins.BoxZoom(),plugins.Zoom())
            plugins.connect(fig,tooltip_3,plugins.Reset(), plugins.BoxZoom(),plugins.Zoom())

            fig_json = mpld3.fig_to_dict(fig)
        return fig_json,Weather_data