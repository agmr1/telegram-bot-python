import qrcode
from threading import Thread
import os
import telebot
import requests
import json
import scrapetube
from youtubesearchpython import VideosSearch
import uuid
from bs4 import BeautifulSoup as bs

API_TOKEN = os.getenv("API_TOKEN")
bot = telebot.TeleBot(API_TOKEN)
usrnm = bot.get_me().username

os.makedirs(os.path.join(os.getcwd(), "image"), exist_ok=True)

def qrc(message):
    try:
        data = " ".join(message.text.split(" ")[1:])
        img = qrcode.make(data)
        file_path = os.path.join(os.getcwd(), "image", f'{uuid.uuid4()}.png')
        img.save(file_path)
        bot.send_photo(chat_id=message.chat.id,
                       reply_to_message_id=message.message_id,
                       photo=open(file_path, 'rb'))
        os.remove(file_path)
    except Exception as e:
        bot.reply_to(message, str(e))

def mulai(message):
    bot.reply_to(message, "/qr {text} for make qrcode")

@bot.message_handler(commands=['start'])
def handle_command(message):
    msg = message
    Thread(target=mulai, args=(msg,)).start()

@bot.message_handler(commands=['qr'])
def qr_command(message):
    if "/qr " in message.text or f"/qr@{usrnm} " in message.text:
        msg = message
        Thread(target=qrc, args=(msg,)).start()
    else:
        bot.reply_to(message, "/qr {text}")

def music_recog(message):
    try:
        msg = bot.reply_to(message, "Wait...")
        fileID = message.reply_to_message.audio.file_id
        file_info = bot.get_file(fileID)
        dl = bot.download_file(file_info.file_path)
        file_path = f"audio{uuid.uuid4()}.mp3"
        with open(file_path, 'wb') as nfl:
            nfl.write(dl)

        with open(file_path, "rb") as file1:
            data = {
                'file': file1,
                'return': 'apple_music,spotify',
                'api_token': 'test'
            }
            result = requests.post('https://api.audd.io/', files=data)
            hasil = json.loads(result.text)
            judul = hasil["result"]["title"]
            album = hasil["result"]["album"]
            artist = hasil["result"]["artist"]
            text1 = f"Title : {judul}\nAlbum : {album}\nArtist : {artist}"
            bot.edit_message_text(chat_id=message.chat.id,
                                  message_id=msg.message_id,
                                  text=text1)

        os.remove(file_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        bot.edit_message_text(chat_id=message.chat.id,
                              message_id=msg.message_id,
                              text=str(e))

@bot.message_handler(commands=['musrec'])
def musrec_command(message):
    try:
        if message.reply_to_message is not None and message.reply_to_message.content_type == 'audio':
            Thread(target=music_recog, args=(message,)).start()
        else:
            bot.reply_to(message, "Reply to an audio message")
    except Exception as e:
        bot.reply_to(message, str(e))

def channel_list(message):
    try:
        msg = bot.reply_to(message, "Wait...")
        title = " ".join(message.text.split(" ")[1:])
        videos = scrapetube.get_channel(channel_username=title)
        x = 0
        smr = []
        videos_list = list(videos)
        for i in range(len(videos_list)-1,-1,-1):
            x+=1
            str1=f"{videos_list[i]['title']['runs'][0]['text']}"
                
            str2="https://www.youtube.com/watch?v="+str(videos_list[i]['videoId'])
                
            smr.append(f"{x}. {str1} : {str2}")
        smr2 = '\n\n'.join(smr)

        file_path = f"smr{uuid.uuid4()}.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"{smr2}")
            f.close()
        
        bot.send_document(message.chat.id, reply_to_message_id=message.message_id, document=open(file_path, "rb"))
        os.remove(file_path)
        bot.delete_message(message.chat.id, msg.message_id)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        bot.edit_message_text(chat_id=message.chat.id,
                              message_id=msg.message_id,
                              text=str(e))

@bot.message_handler(commands=['chls'])
def chls_command(message):
    if "/chls " in message.text or f"/chls@{usrnm} " in message.text:
        msg = message
        Thread(target=channel_list, args=(msg,)).start()
    else:
        bot.reply_to(message, "/chls {channel_username}")

def hitung(message): 
    if message.reply_to_message is not None: 
        if message.reply_to_message.text is not None: 
            bot.reply_to(message, str(len(message.reply_to_message.text))) 
    else: 
        bot.reply_to(message, "Reply to a message")

@bot.message_handler(commands=['count'])
def handle_command(message): 
    msg = message 
    Thread(target=hitung, args=(msg,)).start() 

def cbot(message): 
    try: 
        msg = " ".join(message.text.split(" ")[1:]) 
        url = f"http://api.brainshop.ai/get?bid=153868&key=rcKonOgrUFmn5usX&uid=1&msg={msg}" 
        data = requests.get(url) 
        resp = json.loads(data.text)["cnt"] 
        if "Hi," in resp: 
            if "!" in resp: 
                resp2 = resp.split("Hi,")[1].split("!")[0] 
                resp = resp.replace(resp2, f" {message.chat.first_name}") 
            else: 
                resp2 = resp.split("Hi,")[1].split(",")[0] 
                resp = resp.replace(resp2, f" {message.chat.first_name}") 
        if "Robin" in resp: 
            resp = resp.replace("Robin", f" {message.chat.first_name}") 
        if "ZackyBot" in resp: 
            resp = resp.replace("ZackyBot", "Ai Hayasaka") 
        bot.reply_to(message, resp) 
    except Exception as e: 
        bot.reply_to(message, str(e)) 

@bot.message_handler(commands=['cb'])
def handle_command(message): 
    if "/cb " in message.text or f"/cb@{usrnm} " in message.text: 
        msg = message 
        Thread(target=cbot, args=(msg,)).start() 
    else: 
        bot.reply_to(message, "/cb {text}")

def searvid(msg): 
    try: 
        query = " ".join(msg.text.split(" ")[1:]) 
        videosSearch = VideosSearch(query, limit=10) 
        ls = [] 
        for x in videosSearch.result()["result"]: 
            title = x["title"] 
            link = x["link"] 
            duration = x["duration"] 
            views = x["viewCount"]["text"] 
            channel = x["channel"]["name"] 
            pub = x["publishedTime"] 
            ls.append(f"* {title} : {link}\n* Duration : {duration}\n* Views : {views}\n* Channel : {channel}\n* Published time : {pub}\n") 
        rst = "\n".join(ls) 
        bot.reply_to(msg, rst) 
    except Exception as e: 
        bot.reply_to(msg, str(e)) 

@bot.message_handler(commands=['search'])
def handle_command(message): 
    msg = message 
    if "/search " in msg.text or f"/search@{usrnm} " in msg.text: 
        Thread(target=searvid, args=(msg,)).start() 
    else: 
        bot.reply_to(msg, "/search {title}") 

def weather(msg):
    try:
        location = " ".join(msg.text.split(" ")[1:])
        response = requests.get(f"http://api.weatherapi.com/v1/forecast.json?key=b4c828b2560f44bcbfa125319242404&q={location}&days=1&aqi=no&alerts=no")
        forecast = json.loads(response.text)

        loc = [f"{x} : {forecast['location'][x]}" for x in forecast["location"]]
        current_temp_c = forecast['current']['temp_c']
        current_condition = forecast["current"]["condition"]["text"]

        smr_forecastday_hour_return = []
        smr_forecastday_day_return = []

        for y in range(len(forecast["forecast"]["forecastday"])):
            smr_forecastday_hour_return.append(str(y))
            for x in range(len(forecast["forecast"]["forecastday"][y]["hour"])):
                forecatday_time = forecast["forecast"]["forecastday"][y]["hour"][x]["time"]
                forecastday_condition = forecast["forecast"]["forecastday"][y]["hour"][x]["condition"]["text"]
                forecastday_temp_c = forecast["forecast"]["forecastday"][y]["hour"][x]["temp_c"]
                smr_forecastday_hour = f"time : {forecatday_time}\ntemp_c : {forecastday_temp_c}\ncondition : {forecastday_condition}\n"
                smr_forecastday_hour_return.append(smr_forecastday_hour)

        for y in range(len(forecast["forecast"]["forecastday"])):
            smr_forecastday_day_return.append(str(y))
            for key, value in forecast["forecast"]["forecastday"][y]["day"].items():
                if isinstance(value, dict):
                    value = [f"{k}: {v}" for k, v in value.items()][0]
                smr_forecastday_day = f"{key} : {value}"
                smr_forecastday_day_return.append(smr_forecastday_day)

        locc = '\n'.join(loc)
        dayy = '\n'.join(smr_forecastday_day_return)
        hourr = '\n'.join(smr_forecastday_hour_return)

        smr_final = f"{locc}\ncurrent_temp_c : {current_temp_c}\ncurrent_condition : {current_condition}\n\nforecastday:\n{dayy}\n\nforecastday_hour:\n{hourr}"
        bot.reply_to(msg, smr_final)
    except Exception as e:
        bot.reply_to(msg, str(e))

@bot.message_handler(commands=['weather'])
def weather_command(message):
    if "/weather " in message.text or f"/weather@{usrnm} " in message.text:
        msg = message
        Thread(target=weather, args=(msg,)).start()
    else:
        bot.reply_to(message, "/weather {city}")


bot.infinity_polling()