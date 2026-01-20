US-MX Radar is a pipeline that converts raw radio signals into a push notification. Tool taht runs on a Raspberry Pi 5.

1. Data Ingestion: Thousands of volunteers around the world who have ADS-B antennas in their backyards. Military aircraft broadcast their position via ADS-B.
These volunteers then feed their data to Airplanes.live. The Python script hits Airplanes.live API every 15 seconds. This API specifically filters the
global database to return only aircraft flagged as "Military".

2. Processing Logic: A virtual border has been defined with a list of GPS coordinates (Latitude/Longitude) that roughly trace the US-Mexico border (with Shapely library).
The script remembers where every plane was 15 seconds ago using a Python Dictionary (flight_history). When a plane updates its position, the script draws a straight line
between Point A and Point B (where it is now). Then, the script check whether the line (Plane A -> B) intersect with the line (border). If yes, the plane has physically
crossed the boundary. If no, we update its position in memory and wait. Once a crossing is detected, the script checks the Y value (Latitude). If Previous_Lat > Current_Lat,
the plane moved South (USA -> Mexico). Otherwise, the plane moved North (Mexico -> USA).

3. Notification: Once there is a crossing, requests library send a POST request to https://ntfy.sh/montreal_border_watch. The ntfy server receives this text and immediately pushes it to the app on phone.

4. Systemd: Linux service manager that ensures the script starts at boot and if it crashes, it automatically restarts it within seconds, ensuring 24/7 coverage (due to Raspberry Pi 5).

Tech Stack

- Hardware: Optimized for Raspberry Pi 5 (Compatible with Pi Zero/3/4 or any Linux environment)

- Language: Python 3.x

- Data Source: Airplanes.live (Unfiltered Military Feed)

- Libraries: requests (API), shapely (Computational Geometry)

- Notifications: ntfy.sh

Installation

1. Prerequisites:

Ensure you have Python 3 and pip installed.

sudo apt update
sudo apt install python3-pip

2. Install Dependencies

pip install requests shapely

3. Setup the Script

Download border_watch_free.py to your home directory (or clone this repo).

4. Configuration

Open the script and edit the NTFY_TOPIC variable to set your private notification channel. Download the ntfy app on iOS/Android and subscribe to this topic.

NTFY_TOPIC = "your_secret_topic_name"

Usage

Manual Run (For testing): python3 sky_fence.py

Run 24/7 (Systemd Service): To ensure the detector runs in the background and restarts automatically on reboot:

1. Create the service file: sudo nano /etc/systemd/system/skyfence.service

2. Paste the configuration:

[Unit]

Description=Sky Fence Border Monitor

After=network.target

[Service]

ExecStart=/usr/bin/python3 /home/pi/sky_fence.py

WorkingDirectory=/home/pi

Restart=always

User=pi

[Install]

WantedBy=multi-user.target

3. Enable and start:

sudo systemctl enable skyfence
sudo systemctl start skyfence


