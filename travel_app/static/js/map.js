let map, directionsService, directionsRenderer, geocoder, routePath, weatherChart
        function initMap() {
            // Initialize the map centered on a default location
            map = new google.maps.Map(document.getElementById("map"), {
                center: { lat: 37.7749, lng: -122.4194 }, // Default to San Francisco
                zoom: 10,
            });

            directionsService = new google.maps.DirectionsService();
            directionsRenderer = new google.maps.DirectionsRenderer();
            directionsRenderer.setMap(map);

            // Initialize Geocoder for reverse geocoding
            geocoder = new google.maps.Geocoder();

            // Add click listener to the map to get city name, check route, and fetch weather
            map.addListener("click", (event) => {
                const clickedLocation = event.latLng;
                const latitude = clickedLocation.lat()
                const longitude = clickedLocation.lng()
                const source = document.getElementById("source").value;
                const destination = document.getElementById("destination").value;
                const travelDate = document.getElementById("travel_date").value;
                const travelTime = document.getElementById("travel_time").value;
                const weather_info = document.getElementById("weather-chart-info");
                weather_info.textContent = ""
                fetch(`/get_location_and_weather/?latitude=${latitude}&longitude=${longitude}&origins=${source}&destinations=${destination}&traveldate=${travelDate}&time=${travelTime}`)
                .then(response => response.json())
                .then(data => {
                    document.getElementById("weather-chart").innerHTML = ""; 
                    mpld3.draw_figure("weather-chart", JSON.parse(data.output));
                    const place_details = document.getElementById("city-name")
                    place_details.textContent=data.message;
                    weather_info.textContent = data.weather_response
                    
                    
                })
                .catch(error => console.error("Error:", error));
        }
    )}
           
        function calculateDistanceAndShowRoute() {
            document.getElementById("result").innerHTML = "";
            document.getElementById("weather-chart").innerHTML = ""; 
            document.getElementById("city-name").innerHTML = "";
            document.getElementById("weather-chart-info").innerHTML = "";
            const source = document.getElementById("source").value;
            const destination = document.getElementById("destination").value;
            const travelDate = document.getElementById("travel_date").value;
            const travelTime = document.getElementById("travel_time").value;
            const dateError = document.getElementById("date-error");
            dateError.textContent = "";

            // Get the current UTC date without time
            const nowUTC = new Date();
            nowUTC.setUTCHours(0, 0, 0, 0); // Reset time to midnight for date-only comparison

            // Set valid range: today (inclusive) to 5 days ahead
            const startDate = nowUTC;
            const endDate = new Date(nowUTC);
            endDate.setDate(nowUTC.getDate() + 5); // Add 5 days to today

            // Validate travel date
            if (!travelDate) {
                dateError.textContent = "Travel date is required.";
                return;
            }

            const selectedDate = new Date(travelDate);
            if (selectedDate < startDate || selectedDate > endDate) {
                dateError.textContent = `Please select a date between ${startDate.toISOString().slice(0, 10)} and ${endDate.toISOString().slice(0, 10)} based on available weather data.`;
                return;
            }

            // Validate that all fields are filled
            if (!source || !destination || !travelDate || !travelTime) {
                document.getElementById("result").innerHTML = "<p style='color:red;'>Please fill in all fields.</p>";
                return;
            }

            // Combine date and time for backend processing
            const travelDateTime = `${travelDate} ${travelTime}`;
            fetch(`/get_distance/?origins=${source}&destinations=${destination}&traveldate=${travelDate}&time=${travelTime}`)
                .then(response => response.json())
                .then(data => {
                    console.log("data1",data)
                    document.getElementById("result").innerHTML = `
                        <p><strong>Travel Details:</strong></p>
                        <p>From: ${source}</p>
                        <p>To: ${destination}</p>
                        <p>Travel Date and Time: ${travelDateTime}</p>
                        <p>Distance in miles: ${data["distance_in_miles"]}</p>
                        <p>Distance in kms: ${data["distance_in_kms"]}</p>
                        <p> Estimated Arrival Date and Time: ${data["estimated_arrival_time"]} </p>
                        <p>Duration: ${data["duration"]}</p>
                        <p id ="cities">Cities in between:</p>
                    `;
                    const cities = data["cities"];
                    const divCity = document.getElementById('cities');
                    console.log(cities)
                    for (let city in cities) {
                        if (cities.hasOwnProperty(city)) {
                            const arrivalTime = cities[city]["arrival_time"];
                            const complete_address = cities[city]["address"];
                            const newTimeZone = cities[city]["new_time_zone"];
                            const timeZoneChange = cities[city]["time_zone_changed"]
                            const dur = cities[city]["time_in_minutes"]

                            // Append city details and arrival time
                            divCity.innerHTML += `
                                <p><strong>City:</strong> 
                                <a href="#" onclick="fetchWeatherForCity('${source}','${destination}','${city}','${travelDate}','${travelTime}','${arrivalTime}','${complete_address}')">${city}</a>
                                </p>
                                <p><strong>Complete Address:</strong> ${complete_address}</p>
                                <p><strong>Arrival Time:</strong> ${arrivalTime}</p>
                                <p><strong> Time required to travel from previous location to this location: </strong>${dur} minutes</p>
                                <hr>
                            `;
                            if (timeZoneChange) {
                            divCity.innerHTML += `
                                <p><strong>Note:</strong> Time zone has changed to ${newTimeZone}.</p>
                            `;
                        }

                        divCity.innerHTML += `<hr>`;
                        }
                    }
                    displayRoute(source, destination);
                })
                .catch(error => {
                    console.error("Error fetching distance:", error);
                    document.getElementById("result").innerHTML = error;
                });
        }
        function fetchWeatherForCity(source,destination,city,travelDate,travelTime,arrivalTime, complete_address) {
            const url = `/get_location_and_weather/?&origins=${source}&destinations=${destination}&city=${city}&traveldate=${travelDate}&time=${travelTime}&arrival_time=${arrivalTime}&complete_address=${complete_address}`;
            const weather_info = document.getElementById("weather-chart-info");
            fetch(url)
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        console.error(data.error);
                        document.getElementById('weather-chart').innerHTML = `
                            <p style="color:red;">Error fetching weather data: ${data.error}</p>`;
                        return;
                    }
                    console.log("data2:",data)
                    document.getElementById("weather-chart").innerHTML = ""; 
                    mpld3.draw_figure("weather-chart", JSON.parse(data.output));
                    const place_details = document.getElementById("city-name")
                    console.log(data)
                    place_details.textContent=data.message
                    weather_info.textContent = data.weather_response

                })
                .catch(error => console.error('Error fetching weather for city:', error));
        }
        function displayRoute(source, destination) {
            const request = {
                origin: source,
                destination: destination,
                travelMode: google.maps.TravelMode.DRIVING,
            };

            directionsService.route(request, (result, status) => {
                if (status === google.maps.DirectionsStatus.OK) {
                    directionsRenderer.setDirections(result);
                    routePath = result.routes[0].overview_path; // Save the route path
                } else {
                    document.getElementById("result").innerHTML += `<p style="color: red;">Could not display route: ${status}</p>`;
                }
            });
        }

                // Initialize the map when the page loads
        window.onload = initMap;
//     </script> -->
// </body>
// </html>
