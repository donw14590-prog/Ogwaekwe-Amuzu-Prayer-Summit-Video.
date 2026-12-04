import asyncio, os, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
W, H = 1080, 1920
FPS = 30
VOICE_TEXT = """Something extraordinary is coming to Ogwaekwe Amuzu!

Get ready for three days of power-packed crusade at the Ogwaekwe Amuzu Prayer Summit 2026!

Our theme: Operation, Taking Over the Community Gate!

From the 27th to the 29th of December, 2026.

Three days of prayer, praise, Holy Mass, prophetic words, salvation, deliverance, healing, breakthrough, empowerment, protection, New Year blessings and return journey mercies.

Featuring Reverend Father Bartholomew Mbadiwe, Brother Chief Magistrate Anthony C. Nwusulor, and Reverend Father Anthony Ikenna Nnaji.

Join us at Ogwaekwe Town Hall, Amuzu.

Come with expectation. Come with faith.

Jesus is Lord! You are invited!"""

def font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def cover(path, size=(W,H)):
    im = Image.open(path).convert("RGB")
    sw, sh = size
    scale = max(sw/im.width, sh/im.height)
    im = im.resize((int(im.width*scale), int(im.height*scale)), Image.Resampling.LANCZOS)
    x=(im.width-sw)//2; y=(im.height-sh)//2
    return im.crop((x,y,x+sw,y+sh))

def fit_text(draw, text, max_width, start=92, min_size=38):
    for sz in range(start, min_size-1, -2):
        f=font(sz)
        if draw.textbbox((0,0), text, font=f)[2] <= max_width: return f
    return font(min_size)

def centered(draw, text, y, fill, size=80, maxw=980, stroke=3):
    f=fit_text(draw,text,maxw,size)
    b=draw.textbbox((0,0),text,font=f,stroke_width=stroke)
    x=(W-(b[2]-b[0]))//2
    draw.text((x,y),text,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,12,35))

def card(bg, kicker, headline, sub="", accent=(255,197,38)):
    im=cover(bg)
    # darken and vignette-like overlay for legibility
    shade=Image.new("RGBA",(W,H),(3,10,32,95))
    im=Image.alpha_composite(im.convert("RGBA"),shade).convert("RGB")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((45,70,W-45,H-70),radius=38,outline=accent,width=6)
    centered(d,kicker,250,accent,56)
    lines=textwrap.wrap(headline, 22)
    y=650-(len(lines)-1)*75
    for line in lines:
        centered(d,line,y,(255,255,255),90,990,4); y+=120
    if sub:
        y=max(y+65,1120)
        for line in textwrap.wrap(sub,30):
            centered(d,line,y,(255,238,175),48,990,2); y+=68
    return im

def flyer_scene():
    flyer=Image.open(ASSETS/"original_flyer.jpg").convert("RGB")
    # portrait flyer centered over a blurred darkened full-screen background
    bg=cover(ASSETS/"original_flyer.jpg").filter(ImageFilter.GaussianBlur(28)).convert("RGBA")
    bg=Image.alpha_composite(bg,Image.new("RGBA",(W,H),(0,0,0,110)))
    maxw,maxh=980,1740
    scale=min(maxw/flyer.width,maxh/flyer.height)
    flyer=flyer.resize((int(flyer.width*scale),int(flyer.height*scale)),Image.Resampling.LANCZOS)
    x=(W-flyer.width)//2; y=(H-flyer.height)//2
    bg.alpha_composite(flyer.convert("RGBA"),(x,y))
    return bg.convert("RGB")

def make_scenes():
    gate=ASSETS/"opening_gate_art.png"
    scenes=[]
    im=card(gate,"OGWAEKWE AMUZU","PRAYER SUMMIT 2026","27TH–29TH DECEMBER 2026")
    scenes.append(im)
    im=card(gate,"3 DAYS","POWER-PACKED CRUSADE","Three days of prayer, praise and divine encounter")
    scenes.append(im)
    im=card(gate,"THEME","OPERATION","TAKING OVER THE COMMUNITY GATE")
    scenes.append(im)
    im=card(gate,"DAY 1 • DAY 2 • DAY 3","THREE DAYS OF PURPOSE","Ruth 4:1–11 (Ps 24:7)  •  Proverbs 31:23  •  Proverbs 11:10 (Genesis 18:19)")
    scenes.append(im)
    im=card(gate,"FEATURING","PRAYER • PRAISE • HOLY MASS","Prophetic Word • Salvation • Deliverance • Healing • Breakthrough")
    scenes.append(im)
    im=card(gate,"JOIN US","OGWAEKWE TOWN HALL","AMUZU  •  27TH–29TH DECEMBER 2026")
    scenes.append(im)
    scenes.append(flyer_scene())
    return scenes

async def make_voice():
    # Nigerian English neural voice if available; fall back to a supported male neural voice.
    for voice in ["en-NG-AbeoNeural","en-US-GuyNeural"]:
        try:
            communicate=edge_tts.Communicate(VOICE_TEXT,voice,rate="+4%",volume="+0%")
            await communicate.save(str(OUT/"voice.mp3"))
            return
        except Exception:
            continue
    raise RuntimeError("Could not generate narration. Check GitHub Actions network access.")

def run(cmd):
    subprocess.run(cmd,check=True)

def render(size, filename):
    w,h=size
    scenes=make_scenes()
    concat=OUT/"scenes.txt"
    temp=[]
    # Create 7 animated still-scene clips with slow push-in motion.
    durations=[6,7,10,12,9,8,8]
    for i,(im,dur) in enumerate(zip(scenes,durations)):
        p=OUT/f"scene_{i}.png"
        im.resize((w,h),Image.Resampling.LANCZOS).save(p)
        temp.append((p,dur))
    inputs=[]
    filters=[]
    for i,(p,dur) in enumerate(temp):
        inputs += ["-loop","1","-t",str(dur),"-i",str(p)]
        frames=dur*FPS
        filters.append(f"[{i}:v]scale={w}:{h},zoompan=z='min(zoom+0.0007,1.08)':d={frames}:s={w}x{h}:fps={FPS},setsar=1[v{i}]")
    concat_inputs="".join(f"[v{i}]" for i in range(len(temp)))
    graph=";".join(filters)+f";{concat_inputs}concat=n={len(temp)}:v=1:a=0,format=yuv420p[v]"
    cmd=["ffmpeg","-y",*inputs,"-filter_complex",graph,"-map","[v]","-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","21",str(OUT/"picture.mp4")]
    run(cmd)
    music=ASSETS/"music.mp3"
    if music.exists():
        run(["ffmpeg","-y","-i",str(OUT/"picture.mp4"),"-i",str(OUT/"voice.mp3"),"-stream_loop","-1","-i",str(music),
             "-filter_complex","[1:a]volume=1.0[vo];[2:a]volume=0.16[mu];[vo][mu]amix=inputs=2:duration=first:dropout_transition=2[a]",
             "-map","0:v","-map","[a]","-shortest","-c:v","copy","-c:a","aac","-b:a","192k",str(OUT/filename)])
    else:
        run(["ffmpeg","-y","-i",str(OUT/"picture.mp4"),"-i",str(OUT/"voice.mp3"),"-map","0:v","-map","1:a",
             "-shortest","-c:v","copy","-c:a","aac","-b:a","192k",str(OUT/filename)])

async def main():
    await make_voice()
    render((1080,1920),"ogwaekwe_vertical.mp4")
    render((1920,1080),"ogwaekwe_landscape.mp4")
    print("Finished: output/ogwaekwe_vertical.mp4 and output/ogwaekwe_landscape.mp4")

if __name__=="__main__":
    asyncio.run(main())
