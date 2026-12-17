
import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FACE TRAP</title>
<style>
body{background:#090909;color:white;text-align:center;font-family:Arial;padding:25px}
main{background:#202020;padding:25px;border-radius:20px;max-width:420px;margin:auto}
button{padding:15px;margin:10px;background:#ed5050;color:white;border:0;border-radius:12px;font-size:17px}
video{width:100%;border-radius:15px}
</style>
<main>
<h1>FACE TRAP 😈</h1>
<p>مقلب تصوير!</p>
<p>بموافقتك، ستُفتح الكاميرا. لن تُرسل صورة إلا بعد ضغطك على زر الإرسال.</p>
<button onclick="startCamera()">موافق، تشغيل الكاميرا</button>
<video id="video" autoplay playsinline muted></video>
<br>
<button id="send" disabled onclick="sendPhoto()">التقاط الصورة وإرسالها</button>
<p id="status"></p>
</main>
<script>
let stream;
async function startCamera(){
 try{
  stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:"user"}});
  video.srcObject=stream;
  send.disabled=false;
  status.textContent="الكاميرا تعمل. اضغط إرسال إذا كنت موافقاً.";
 }catch(e){status.textContent="لم تسمح بتشغيل الكاميرا."}
}
async function sendPhoto(){
 if(!stream)return;
 send.disabled=true;
 let c=document.createElement("canvas");
 c.width=video.videoWidth;c.height=video.videoHeight;
 c.getContext("2d").drawImage(video,0,0);
 let b=await new Promise(r=>c.toBlob(r,"image/jpeg"));
 let f=new FormData();f.append("photo",b,"photo.jpg");
 let res=await fetch("/send-photo",{method:"POST",body:f});
 let data=await res.json();
 status.textContent=data.ok?"تم الإرسال!":"تعذر الإرسال.";
 send.disabled=false;
}
</script>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/send-photo", methods=["POST"])
def send_photo():
    if not BOT_TOKEN or not CHAT_ID:
        return jsonify(ok=False), 500
    photo = request.files.get("photo")
    if not photo:
        return jsonify(ok=False), 400
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    result = requests.post(
        url,
        data={"chat_id": CHAT_ID},
        files={"photo": photo},
        timeout=30
    )
    return jsonify(ok=result.ok)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
