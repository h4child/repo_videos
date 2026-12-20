import certifi, asyncio, json, subprocess
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import edge_tts
LINES=["Eu estou escondido DENTRO de um cavalo morto, no meio da guerra!",
"Você é maluco! Os alemães vão te ver!",
"Olha só: as balas passam rente ao cavalo, e eu estou a cem passos do inimigo!",
"Tenho um fio de telefone ligado nos meus amigos. Cada soldado que eu vejo, eu aviso!",
"Eles vão sentir o cheiro e te achar!",
"Opa... um soldado inimigo vem andando devagar na minha direção!",
"Ele cutuca o cavalo com a baioneta... eu seguro a respiração!",
"E o segredo? Esse cavalo nunca foi de verdade!",
"Na noite passada, trocamos o cavalo morto por um de papel, feito sob medida pra mim!",
"Ele vira as costas, e eu aviso pelo fio... Então, da próxima vez que você vir um cavalo morto na guerra... talvez eu esteja escondido DENTRO de um cavalo morto, no meio da guerra!"]
VOICE=["pt-BR-AntonioNeural"]*10
async def m():
    for i,t in enumerate(LINES):
        rate,pitch=("+12%","-2Hz") if i in(1,4) else ("+10%","-6Hz")
        v="pt-BR-AntonioNeural"
        await edge_tts.Communicate(t,v,rate=rate,pitch=pitch).save(f"l{i}.mp3")
asyncio.run(m())
durs=[]
for i in range(10):
    o=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"l{i}.mp3"]).decode().strip()
    durs.append(float(o))
print(durs, sum(durs))
json.dump(durs,open("durs.json","w"))
