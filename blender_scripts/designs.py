"""Translate the attached thirty single-view illustrations into a parameter sheet.
No external models or facial textures. Save byte-identical prints for the inspector.
The two environment drawings have their own file records.
"""
from pathlib import Path
import json, hashlib, zipfile, shutil
import numpy as np
from PIL import Image
from io import BytesIO
ROOT=Path(__file__).resolve().parents[1]
REFS=ROOT/'references'
# Identifier / local name / silhouette / height estimate / hairstyle family, tufts, length /
# top, underlayer, accent, hair, shine, skin, iris • RGB targets for measured swatches.
# Equipment visible in the print is secured during running.
TABLE="""
Naruto|Наруто Узумаки|standard 1.77|sun 15 .28|FA823D 342E38 E9582B FFC92E FFE777 FFD2B1 3398DD|track|leaf|zip jacket, orange trousers, red back swirl, hip and thigh pouch, three cheek streaks|91 99 84
Sasuke|Саске Учиха|agile 1.79|duck 13 .41|EEE3DE 29283F 825491 171622 343549 F8D9C6 302333|rope|none|open ivory shirt, coiled purple belt, dark split apron, straight sword and scabbard|96 93 92
Sakura|Сакура Харуно|agile 1.66|petal 12 .30|98273D 34293B D899A4 F291A3 FFC1C0 FBD2BB 5C9B72|medic|ribbon|red sleeveless zipper tunic, pink overskirt and elbow sleeves, gloves, knee-high sandals|88 95 93
Kakashi|Какаси Хатаке|standard 1.82|silver 13 .41|6F7758 20233B B84545 A7A9C3 E0E1F0 F7C9A6 35323E|vest|tilted|flak vest, tilted plate over left eye, black face mask, red swirl patch, orange book|94 89 99
Itachi|Итачи Учиха|agile 1.79|raven 10 .65|22202B 27243B B5393B 191927 343044 F5C7AC BE292E|cloud|slash|split scarlet-lined cloud mantle, long sidelocks, necklace and eye creases|92 90 98
Madara|Мадара Учиха|standard 1.88|storm 16 1.02|942D36 282742 E5B278 111321 30334E F6C6A7 B53236|lamellar|none|laced crimson breastplate, layered shoulder plates and hip guards over indigo, sweeping shag and fringe over right eye|94 96 92
Obito|Обито Учиха|standard 1.81|bristle 12 .24|23202A 312D3B BC3334 211D23 362B30 DBA788 AF1C24|cloud|vortex|orange spiral mask with one red eye, black gloves and red cloud cloak|89 96 96
Minato|Минато Намикадзе|standard 1.81|flash 14 .34|697056 242945 B63730 FFC12D FFE982 FFCCA4 247AC4|hokage|leaf|ivory mantle with red flame hem, green vest, long gold side locks and three-pronged kunai|99 98 88
Jiraiya|Дзирайя|heavy 1.98|mane 15 1.15|706F50 64654C 942932 E1DCE0 FFF9F2 EFB991 3A3131|sage|oil|white mane, oil forehead plate, red eye trails, red sleeveless overcoat, large crosswise scroll and clogs|85 94 87
Tsunade|Цунаде|standard 1.71|twins 10 .64|ADA192 312E4A 405839 C59A60 FAD891 FAD3AB 855127|healer|gem|forehead diamond, low blond twin tails, sage green haori, wrap blouse and indigo obi|86 96 94
Orochimaru|Орочимару|agile 1.83|snake 11 .91|D9BF9A 353042 86558F 201D25 443E4B F4E7DF D6AB3C|snake|none|slit pupils and violet makeup, straight black hair, sand tunic and looped purple rope|92 87 95
Gaara|Гаара|agile 1.70|sand 14 .28|72232B 551C27 B88A59 8B232A C34140 F8CFBC 6DCEC0|sand|love|love glyph, dark liner, maroon coat with grey cuirass, diagonal strap and stoppered sand gourd|83 91 99
Lee|Рок Ли|agile 1.75|bowl 15 .22|25604B 245440 F68F32 121116 241F21 F6C09A 16151A|lotus|waist|gloss bowl cut, round eyes, thick brows, green suit, white wrist wraps, red sash and orange gaiters|99 97 91
Neji|Нэдзи Хьюга|agile 1.77|silk 10 .92|E8DACB D9C9BB 39303B 342623 584138 FBD8BC CCC4DC|linen|leaf|white wrap jacket, black folded sash, pale eyes and tied low brown hair|93 89 98
Hinata|Хината Хьюга|agile 1.66|indigo 12 .78|AB93BB 32334F E6D4C0 24233E 49486A FCE0D0 D8D5EE|hood|neck|dark blunt bangs, lavender jacket, ivory hood and sleeves, pale eyes and neck plate|89 91 97
Shikamaru|Сикамару Нара|standard 1.79|pine 9 .46|667255 2A2830 C3BAB7 231E21 40353A EEC19C 382D2D|vest|arm|high black pineapple ponytail, olive flak pockets, mesh cuffs, silver plate on upper arm|87 89 99
Guy|Майто Гай|heavy 1.86|bowl 16 .24|687955 24513D F39136 100F11 302B2F F2BE96 251D1F|vest|waist|bowl haircut, thick brows, green flak vest, wrapped hands, red sash and orange gaiters|98 99 85
Pain|Пейн · Тэндо|standard 1.84|sun 15 .27|22202E 2E293B B02F36 EF6D28 FF9735 E2AB90 A586B9|cloud|rain|horizontal slash over rain protector, concentric purple eyes, black bridge and ear studs|91 96 94
Konan|Конан|agile 1.72|flower 10 .39|282534 242134 B4303F 565B90 898BC4 F7D2C0 BF943E|cloud|flower|paper rose over side bun, lavender fringe, lip stud and paper butterfly|92 90 97
Deidara|Дейдара|agile 1.73|tail 11 .77|252331 29263C B13036 ECB51A FFDF57 F7C498 328ED4|cloud|stone|blond high tail and long fringe over left eye, clay bird, forehead protector|94 96 85
Sasori|Сасори|agile 1.69|petals 15 .27|23212B 30293C AE313B A42B3E DE5361 F3CCB3 794036|cloud|none|tousled red hair, cloud collar, puppet ring and finger threads|90 91 96
Kisame|Кисамэ Хосигаки|heavy 1.99|shark 11 .28|22202B 322E3A AD3136 22283F 384365 9DA7BF 555A61|cloud|mist|blue-grey skin, gills, teeth, brown sling and wrapped Samehada|84 98 89
Hidan|Хидан|standard 1.81|slick 11 .32|24212C 25232C BA2432 B4AEAC E1DADC EEC2A7 874256|open|neck|slicked silver hair, open mantle, triangle pendant and triple crescent scythe|91 95 88
Kakuzu|Какудзу|heavy 1.93|cowl 8 .19|22202B 332C3C A22D35 2F2938 46404C 99644E 65A963|cloud|hood|dark hood and mask with waterfall plate, green eyes and sewn wrists|85 92 94
Bee|Киллер Би|heavy 1.95|cloud 10 .23|F0E6DE 322D42 8B1B32 F7ECD0 FFF6DA AC6747 302026|rap|cloud|dark glasses, blond goatee, white scarf, Cloud plate, red sash and seven sword hilts|95 94 91
Raikage|Четвёртый Райкаге · Эй|heavy 2.03|lion 11 .44|EDE8E5 E5DDCF D7A34C C4A060 F2D396 99573E 593524|lightning|none|swept blond mullet and moustache, white open mantle, lion belt, white trousers, triple gold cuffs|97 99 83
Shisui|Сисуи Учиха|standard 1.78|curl 14 .30|6A7454 272638 C53D40 1B1922 353243 F5C5A3 BC2633|vest|leaf|curled spikes, Leaf plate, green vest, Uchiha fan and shoulder tanto|98 95 94
Hashirama|Хасирама Сэндзю|standard 1.87|river 11 1.03|8C2831 282639 5E171F 15121D 38313C F3B788 54342E|lamellar|leaf|long straight flowing hair, Leaf band, dark red lamellar cuirass and vambraces|93 92 97
Tobirama|Тобирама Сэндзю|standard 1.85|frost 14 .31|334978 20212D DED9D3 D0CDDA FCF8FB EBBF9D AF3D33|lamellar|steel|steel face guard, red cheek strokes, white fur mantle, blue plates and silver bracers|97 91 97
Zabuza|Дзабудза Момоти|heavy 1.89|bristle 13 .29|24212E 958B96 DED3C3 12111D 393343 DEAE90 463333|mist|bandage|bandaged lower face, black sleeveless shirt, striped trousers, spotted guards and cutout Kubikiribocho|90 95 90
""".strip()
def observed(raw,targets):
    img=Image.open(BytesIO(raw)).convert('RGB')
    pix=np.asarray(img).reshape(-1,3)
    bins=np.bincount(pix.astype(np.int32)@np.array([65536,256,1]))
    chips=np.flatnonzero(bins>6)
    sw=np.stack([chips//65536,(chips//256)%256,chips%256],axis=1)
    def pick(value):
        target=np.array(list(bytes.fromhex(value)))
        d=((sw-target)**2).sum(axis=1)
        j=np.argmin(d)
        return ('%06X'%chips[j]) if d[j]<900 else value
    return dict(zip(('cloth','under','accent','base','tip','skin','iris'),map(pick,targets.split())))
def build():
    research=json.loads((REFS/'online.json').read_text(encoding='utf8'))
    data=json.loads((REFS/'roster_refs.json').read_text(encoding='utf8'))
    prints=ROOT/'public'/'prints'
    prints.mkdir(exist_ok=True,parents=True)
    roster=[]
    with zipfile.ZipFile(ROOT/'illustrations'/'Naruto_30.zip') as archive:
        for i,row in enumerate(TABLE.splitlines()):
            name,ru,profile,style,palette,outfit,band,gear,stats=row.split('|')
            record=research[i]
            file=Path(record['study']['file'])
            raw=archive.read('png/'+file.name)
            assert hashlib.sha256(raw).hexdigest()==record['study']['sha256']
            slug=file.stem[3:].lower()
            (prints/(slug+'.png')).write_bytes(raw)
            build,height=profile.split()
            shape,count,length=style.split()
            pace,burst,control=map(int,stats.split())
            scheme=observed(raw,palette)
            record['adaptation']=dict(print=file.name,brow=band,cut=outfit,features=gear,measured_or_matched_srgb=scheme,
                                      silhouette=style,build=profile,proportions='Estimated standing metres excluding hair plume. Heads enlarged for tracking camera readability.')
            roster.append(dict(no=i+1,name=name,full=record['subject'],ru=ru,slug=slug,build=build,heightM=float(height),
                        hair=dict(shape=shape,spikes=int(count),tail=float(length)),palette=scheme,
                        outfit=outfit,band=band,pace=pace,burst=burst,control=control))
    assert len(roster)==30 and len(set(h['slug'] for h in roster))==30
    order=[1,6,26,2]+[i for i in range(1,31) if i not in (1,6,26,2)]
    roster=[dict(id=j,**roster[n-1]) for j,n in enumerate(order)]
    for row in data['environment']:
        assert hashlib.sha256((ROOT/row['file']).read_bytes()).hexdigest()==row['sha256']
    data.update(production='Naruto • Konoha Tree Race',research=research,racers=roster,
        scope='Adaptation of 30 PNGs provided in illustrations/Naruto_30.zip plus both supplied Konoha designs. Sheet order is no. Internal race order id starts with three validation builds. All meshes authored locally.',
        translation='Research supplies identity and accessory context. The supplied illustration takes precedence for era, costume, palette and silhouette. Manual sRGB targets snap to nearby common exact pixels if within 30 RGB units. Palette values are garment and hair inputs, not certified production colours. Single-view drawings do not establish true heights, hidden surfaces or rig positions. Gear secured for motion. Ties and long locks are swept into the slipstream.')
    (REFS/'roster_refs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    (ROOT/'src'/'racers.json').write_text(json.dumps(roster,ensure_ascii=False,indent=2),encoding='utf8')
    print('Attached prints',len(roster),'Konoha concepts',len(data['environment']))
if __name__=='__main__':build()
