# Library imports
import sys
import tkinter as tk
import requests as rq
import calendar
import os

from datetime import datetime
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageEnhance
from time import strftime
from dotenv import load_dotenv

# Load the environment variables from the .env file
load_dotenv()

# Weather and forecast URL
weather_url = "http://api.openweathermap.org/data/2.5/weather"
forecast_url = "http://api.openweathermap.org/data/2.5/forecast"

# API key for OpenWeatherMap
API_KEY = os.getenv(API_KEY)

def get_weather_data(API_KEY, city):
    try:
        response = rq.get(forecast_url, params={"q": city, "appid": API_KEY}, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data
    except rq.RequestException as e:
        print("Weather request failed:", e)
        return None
    
def Load_and_crop_icons(filepath):
    try:
        sheet = Image.open(filepath).convert("RGBA")
    except FileNotFoundError:
        print(f"Error: could not find {filepath}.")
        return{}
    w, h = sheet.size #width and high size of icon
    col_w = w // 5
    col_h = h // 2
    icons = {}

    keys = ["clear", "clouds", "temperature", "atmosphere", "rain", "snow", "thunderstorm", "cold"]
    
    idx = 0
    for y in range(2):
        for x in range(5):
            if idx >= len(keys):
                break
            box = (x * col_w, y * col_h, (x + 1) * col_w, (y + 1) * col_h)
            icons[keys[idx]] = sheet.crop(box)
            idx += 1
    return icons
# Weather data
def display_weather(data):
    if not data:
        err_label = tk.Label(root, text="Weather data unavailable", font=("Helvetica", 18))
        err_label.pack(pady=10)
        return

    # only gives five day forcast data
    daily_forecasts = []
    seen_dates = set()

    #Filter for ONE forecast around noon
    for item in data.get("list", []):
        date_str = item.get("dt_txt", "").split(" ")[0]
        if date_str not in seen_dates and "12:00:00" in item.get("dt_txt",""):
            daily_forecasts.append(item)
            seen_dates.add(date_str)
            if len(daily_forecasts) == 5:
                break

    if not daily_forecasts:
        err_label = tk.Label(root, text="No forecast data found", font=("helvetica", 18))
        err_label.pack(pady=10)
        return
    
    weather_desc = daily_forecasts[0]["weather"][0]["main"]
    
    #picks weather icons
    if weather_desc in ['Mist', 'Smoke', 'Haze', 'Dust', 'Fog', 'Sand', 'Ash', 'Squall', 'Tornado']:
        active_condition = "atmosphere"
    elif weather_desc in ['Drizzle']:
        active_condition = "rain"
    else:
        active_condition = weather_desc.lower()

    custom_icons_frame = tk.Frame(root, bg="#e4eaf0")
    custom_icons_frame.pack(pady=15)
    custom_icons_frame.image_refs = []

    # loads icons
    weather_icons = Load_and_crop_icons("weather_icons.png")

    row_frame1 = tk.Frame(custom_icons_frame, bg="#e4eaf0")
    row_frame1.pack()
    row_frame2 = tk.Frame(custom_icons_frame, bg="#e4eaf0")
    row_frame2.pack()

    for idx, (condition, img) in enumerate(weather_icons.items()):
        img = img.resize((50, 50), Image.Resampling.LANCZOS)

        # gray out icons that are not the active condition
        if condition != active_condition:
            grayscale = img.convert("L")
            alpha = img.split()[3]
            img = Image.merge("RGBA", (grayscale, grayscale, grayscale, alpha))
            img.putalpha(ImageEnhance.Brightness(alpha).enhance(0.2))

        photo_icon = ImageTk.PhotoImage(img)
        custom_icons_frame.image_refs.append(photo_icon)

        # 5 icons in first row, 3 in the second row
        parent_frame = row_frame1 if idx < 5 else row_frame2
        icon_lbl = tk.Label(parent_frame, image=photo_icon, bg="#e4eaf0")
        icon_lbl.pack(side="left", padx=6, pady=5)
    
# Stretches the date text to fit the theme

def stretch_text():
    img = Image.new("RGB", (300, 90), color="#e4eaf0")
    draw = ImageDraw.Draw(img)
    draw.text((35, -10), datetime.now().strftime("%d"), font=ImageFont.truetype("arial.ttf", 100), fill="black")
    img = img.resize((400, 500), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)

# GUI class for the portal date display
root = tk.Tk()
root.title("Portal Display")
root.geometry("512x1024")
root.configure(bg="#e4eaf0")

#display the stretched date text
photo_image = stretch_text()
top_label = tk.Label(root, image=photo_image,  bg="#e4eaf0")
top_label.image = photo_image
top_label.pack(pady=30)

def ProgressBar():
    now = datetime.now()
    
    # Calculate the total number of days in the current month
    total_days = calendar.monthrange(now.year, now.month)[1]
    current_day = now.day

    # Creation of bar section 
    img = Image.new("RGB", (420, 110), color="#e4eaf0")
    draw = ImageDraw.Draw(img)
    
    # Add the day oout of the month text
    font = ImageFont.truetype("arial.ttf", 20)
    draw.text((15, 5), f"{now.day}/{total_days}", font=font, fill="black")

    # just a line lol
    draw.line((0, 36, 405, 36), fill="black", width=4)
    
    # Creating bars
    bar_w = 6
    gap = 4
    for i in range(total_days):
        x1 = i * (bar_w + gap)
        x2 = x1 + bar_w
        y1 = 44
        y2 = 95

        # Fill the rectangle with black if it's the current day or past days, otherwise fill it with slate gray
        color = "black" if (i + 1) <= current_day else "#b8bfc6"
        draw.rectangle([x1, y1, x2, y2], fill=color)

    return ImageTk.PhotoImage(img)

def aperture_logo():
    img = Image.new("RGB", (400, 60), color="#e4eaf0")
    draw = ImageDraw.Draw(img)

    #camera aperture logo / name
    cx, cy, r = 110, 30, 16
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline="black", width=3)
    draw.ellipse([cx-6, cy-6, cx+6, cy+6], fill="e4eaf0", outline="black", width=2)
    f_bold = ImageFont.truetype("arialbd.ttf", 16)
    f_sub = ImageFont.truetype("arial.ttf", 10)
    draw.text((138,13), "APERTURE", font=f_bold, fill="black")
    draw.text((140, 33), "LABORATORIES", font=f_sub, fill="black")
    return ImageTk.PhotoImage(img)
    

# Display the progress bar
bar_image = ProgressBar()
bar_label = tk.Label(root, image=bar_image, bg="#e4eaf0")
bar_label.image = bar_image
bar_label.pack(pady=0)

command = get_weather_data(API_KEY, "New York")  # Replace "New York" with your desired city

# Display the fetched weather data on the GUI
display_weather(command)

root.mainloop()