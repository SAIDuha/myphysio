"""Les 150 mouvements de départ : zone, noms, consignes, positions du bonhomme.

Tous arrivent en « brouillon ». Aucun ne peut être donné à un patient avant
d'avoir été relu et validé par le kinésithérapeute.
Options : u = un côté à la fois, t = position à tenir (secondes),
          e = possible avec élastique, c = possible avec charge légère.
"""

ZONES = ["Cou", "Épaule", "Coude et main", "Dos", "Hanche", "Genou", "Cheville et pied", "Équilibre", "Respiration"]

# ---------- positions de base, vues de côté ----------
DEB = dict(s=[195, 65], h=[195, 150], fa=[200, 278], fb=[188, 278], m=[204, 139])
ASS = dict(s=[155, 130], h=[160, 222], fa=[225, 278], fb=[218, 278], m=[192, 197])
DOS = dict(s=[95, 272], h=[180, 272], fa=[255, 278], fb=[262, 278], m=[168, 278])
LON = dict(s=[95, 272], h=[180, 272], fa=[308, 276], fb=[306, 277], m=[168, 278], pa=-80, pb=-80)
VEN = dict(s=[95, 268], h=[180, 270], fa=[308, 274], fb=[306, 276], m=[62, 282], pa=12, pb=12)
FLA = dict(s=[95, 262], h=[180, 264], fa=[308, 260], fb=[306, 275], m=[150, 246], pa=-10, pb=10)
QUA = dict(s=[250, 202], h=[166, 204], ka=[170, 274], kb=[176, 274], fa=[108, 278], fb=[114, 278], m=[256, 276], pa=165, pb=165)
SER = dict(s=[180, 121], h=[180, 206], ka=[242, 212], fa=[242, 278], kb=[184, 274], fb=[120, 278], pb=165, m=[214, 188])
# ---------- positions de base, vues de face ----------
FDE = dict(b=[200, 160], fg=[183, 280], fd=[217, 280], hg=[158, 156], hd=[242, 156])
FAS = dict(b=[200, 206], kg=[178, 228], kd=[222, 228], fg=[178, 281], fd=[222, 281], hg=[176, 204], hd=[224, 204])
CH, CF = ["chaise", 2], ["chaisef"]
BUSTE = [110, 34, 180, 144]
BUSTC = [66, 48, 180, 144]


def _mv(vue, base, a=None, b=None, **k):
    A, B = dict(base), dict(base)
    A.update(a or {})
    B.update(b or {})
    for x in set(A) | set(B):
        A.setdefault(x, 0)
        B.setdefault(x, 0)
    return dict(vue=vue, a=A, b=B, **k)


def C(base, a=None, b=None, **k):
    return _mv("cote", base, a, b, **k)


def F(base, a=None, b=None, **k):
    return _mv("face", base, a, b, **k)


def G(vue, a, b, **k):
    return _mv(vue, {}, a, b, **k)


M = []


def zone(nom):
    def ajoute(fr, de, cfr, cde, mouvement, s=3, f=10, o=""):
        op = o.split()
        tenu = next((int(x[1:]) for x in op if x[0] == "t" and x[1:].isdigit()), 0)
        if tenu:
            mouvement["tenu"] = tenu
        M.append(dict(zone=nom, nom_fr=fr, nom_de=de, consigne_fr=cfr, consigne_de=cde, mouvement=mouvement,
                      series=s, fois=f, tenu=tenu, un_cote="u" in op, elastique="e" in op, charge="c" in op))
    return ajoute


# ============================================================ COU (12)
x = zone("Cou")
x("Tourner la tête", "Kopf drehen", "Tournez doucement la tête d'un côté, puis de l'autre, sans forcer.", "Drehen Sie den Kopf langsam zur einen und dann zur anderen Seite, ohne Druck.",
  F(FAS, dict(ro=-1), dict(ro=1), acc=[CF], cadre=BUSTE), 2, 10)
x("Pencher la tête", "Kopf seitlich neigen", "Approchez l'oreille de l'épaule, sans lever l'épaule.", "Neigen Sie das Ohr zur Schulter, ohne die Schulter zu heben.",
  F(FAS, dict(te=-24), dict(te=24), acc=[CF], cadre=BUSTE), 2, 10)
x("Menton vers la poitrine", "Kinn zur Brust", "Baissez le menton vers la poitrine, puis remontez doucement.", "Senken Sie das Kinn zur Brust und heben Sie es langsam wieder.",
  C(ASS, None, dict(te=34), acc=[CH], cadre=BUSTC), 2, 10)
x("Regarder vers le haut", "Nach oben schauen", "Levez le regard vers le plafond, sans jeter la tête en arrière.", "Schauen Sie zur Decke, ohne den Kopf nach hinten zu werfen.",
  C(ASS, None, dict(te=-24), acc=[CH], cadre=BUSTC), 2, 8)
x("Double menton", "Doppelkinn", "Reculez le menton en gardant le regard droit devant vous.", "Ziehen Sie das Kinn nach hinten, der Blick bleibt geradeaus.",
  C(ASS, dict(av=9), dict(av=-5), acc=[CH], cadre=BUSTC), 3, 10, "t5")
x("Hausser les épaules", "Schultern hochziehen", "Montez les épaules vers les oreilles, puis relâchez complètement.", "Ziehen Sie die Schultern zu den Ohren und lassen Sie sie ganz los.",
  F(FAS, None, dict(ep=13), acc=[CF], cadre=[100, 40, 200, 160]), 2, 12, "c")
x("Rouler les épaules", "Schultern kreisen", "Faites rouler les épaules vers l'arrière, en grands cercles lents.", "Kreisen Sie die Schultern langsam und groß nach hinten.",
  C(ASS, dict(s=[166, 130]), dict(s=[145, 124]), acc=[CH], cadre=[56, 48, 200, 160]), 2, 12)
x("Étirement du trapèze", "Trapezmuskel dehnen", "Posez la main sur la tête et laissez-la pencher sur le côté, sans tirer.", "Legen Sie die Hand auf den Kopf und lassen Sie ihn zur Seite sinken, ohne zu ziehen.",
  F(FAS, dict(hd=[216, 70], cd=[250, 88]), dict(te=26, hd=[226, 78], cd=[258, 96]), acc=[CF], cadre=[104, 34, 190, 152]), 2, 3, "u t20")
x("Pousser la tête sur le côté", "Kopf seitlich gegen die Hand", "Poussez la tête contre la main, sans que la tête bouge.", "Drücken Sie den Kopf gegen die Hand, der Kopf bewegt sich nicht.",
  F(FAS, dict(hd=[224, 86], cd=[252, 124]), dict(te=5, hd=[225, 87], cd=[254, 124]), acc=[CF], cadre=BUSTE), 3, 5, "u t5")
x("Pousser le front dans la main", "Stirn gegen die Hand", "Poussez le front contre la main, sans que la tête bouge.", "Drücken Sie die Stirn gegen die Hand, der Kopf bewegt sich nicht.",
  C(ASS, dict(m=[186, 82], ca=[194, 122]), dict(te=5, m=[187, 83], ca=[195, 122]), acc=[CH], cadre=BUSTC), 3, 5, "t5")
x("Regarder sous le bras", "Unter den Arm schauen", "Tournez la tête et baissez le nez vers l'aisselle, jusqu'à sentir l'étirement.", "Drehen Sie den Kopf und senken Sie die Nase zur Achsel, bis Sie die Dehnung spüren.",
  F(FAS, None, dict(te=16, ro=0.9), acc=[CF], cadre=BUSTE), 2, 3, "u t20")
x("Serrer les omoplates", "Schulterblätter zusammenziehen", "Tirez les coudes en arrière et serrez les omoplates.", "Ziehen Sie die Ellbogen nach hinten und die Schulterblätter zusammen.",
  C(ASS, dict(m=[196, 168], ca=[162, 170]), dict(s=[160, 130], m=[152, 168], ca=[120, 156]), acc=[CH], cadre=[50, 50, 200, 160]), 3, 10, "t5 e")

# ============================================================ ÉPAULE (22)
x = zone("Épaule")
x("Lever le bras devant", "Arm nach vorne heben", "Montez le bras tendu devant vous, puis redescendez lentement.", "Heben Sie den gestreckten Arm nach vorne und senken Sie ihn langsam.",
  C(DEB, None, dict(m=[253, 22]), ga=1), 3, 10, "u e c")
x("Lever les bras sur les côtés", "Arme seitlich heben", "Écartez les bras jusqu'à la hauteur des épaules, puis redescendez.", "Heben Sie die Arme seitlich bis auf Schulterhöhe und senken Sie sie wieder.",
  F(FDE, None, dict(hg=[98, 84], hd=[302, 84])), 3, 10, "e c")
x("Lever le bras allongé", "Arm im Liegen heben", "Allongé sur le dos, levez le bras tendu vers le plafond puis derrière la tête.", "Heben Sie in Rückenlage den gestreckten Arm zur Decke und dann hinter den Kopf.",
  C(DOS, None, dict(m=[36, 226], mb=[170, 280]), ba=1), 3, 10, "u c")
x("Balancier du bras", "Arm pendeln", "Penché en avant, laissez pendre le bras et balancez-le doucement.", "Beugen Sie sich nach vorne, lassen Sie den Arm hängen und pendeln Sie sanft.",
  C(DEB, dict(s=[246, 118], h=[174, 162], fa=[204, 278], fb=[192, 278], m=[214, 184], mb=[256, 190]), dict(s=[246, 118], h=[174, 162], fa=[204, 278], fb=[192, 278], m=[286, 178], mb=[256, 190])), 2, 20, "u")
x("Ouvrir l'avant-bras", "Unterarm nach außen drehen", "Gardez le coude collé au corps et écartez la main vers l'extérieur.", "Der Ellbogen bleibt am Körper, führen Sie die Hand nach außen.",
  F(FDE, dict(cd=[238, 120], hd=[204, 124]), dict(cd=[238, 120], hd=[276, 122])), 3, 12, "u e")
x("Ramener l'avant-bras", "Unterarm nach innen drehen", "Gardez le coude collé au corps et ramenez la main vers le ventre.", "Der Ellbogen bleibt am Körper, führen Sie die Hand zum Bauch.",
  F(FDE, dict(cd=[238, 120], hd=[276, 122]), dict(cd=[238, 120], hd=[202, 126]), acc=[["elastique", "hd", 392, 122]]), 3, 12, "u")
x("Tirer l'élastique vers soi", "Band zu sich ziehen", "Tirez l'élastique vers le ventre en serrant les omoplates.", "Ziehen Sie das Band zum Bauch und die Schulterblätter zusammen.",
  C(DEB, dict(m=[262, 92], fa=[210, 278], fb=[176, 278]), dict(m=[208, 112], ca=[158, 106], fa=[210, 278], fb=[176, 278]), acc=[["elastique", "m", 380, 92]]) , 3, 12)
x("Tirer l'élastique vers le bas", "Band nach unten ziehen", "Bras tendu en hauteur, tirez l'élastique vers la hanche.", "Ziehen Sie das Band mit gestrecktem Arm von oben zur Hüfte.",
  C(DEB, dict(m=[250, 24]), dict(m=[216, 138]), acc=[["elastique", "m", 370, -10]]), 3, 12)
x("Pompe au mur", "Wandliegestütz", "Mains au mur, pliez les coudes puis repoussez-vous, le corps bien droit.", "Hände an die Wand, beugen Sie die Ellbogen und drücken Sie sich ab, der Körper bleibt gerade.",
  C(DEB, dict(s=[222, 72], h=[190, 150], fa=[146, 278], fb=[138, 278], m=[294, 78]), dict(s=[258, 84], h=[208, 154], fa=[146, 278], fb=[138, 278], m=[294, 82]), ba=1, acc=[["mur", 301]]), 3, 10)
x("Pousser les omoplates au mur", "Schulterblätter an der Wand", "Bras tendus au mur, avancez puis reculez les omoplates sans plier les coudes.", "Arme gestreckt an der Wand: schieben Sie die Schulterblätter vor und zurück, ohne die Ellbogen zu beugen.",
  C(DEB, dict(s=[234, 76], h=[196, 152], fa=[160, 278], fb=[152, 278], m=[292, 78]), dict(s=[218, 72], h=[190, 152], fa=[160, 278], fb=[152, 278], m=[292, 78]), acc=[["mur", 299]]), 3, 12)
x("Marcher avec les doigts au mur", "Finger an der Wand hochlaufen", "Faites monter les doigts le long du mur, le plus haut possible sans douleur.", "Laufen Sie mit den Fingern so hoch wie möglich die Wand hinauf, ohne Schmerzen.",
  C(DEB, dict(m=[254, 108]), dict(m=[254, 18]), acc=[["mur", 262]]), 2, 10, "u")
x("Main dans le dos", "Hand auf den Rücken", "Passez la main dans le dos et montez-la doucement.", "Führen Sie die Hand auf den Rücken und schieben Sie sie langsam nach oben.",
  C(DEB, dict(m=[178, 150], ca=[164, 108]), dict(m=[176, 112], ca=[148, 104], mb=[210, 140])), 2, 10, "u")
x("Bras croisé devant", "Arm vor der Brust dehnen", "Amenez le bras devant la poitrine et tenez-le avec l'autre main.", "Führen Sie den Arm vor die Brust und halten Sie ihn mit der anderen Hand.",
  F(FDE, dict(hd=[226, 104], cd=[250, 116], hg=[176, 122], cg=[156, 116]), dict(hd=[158, 96], cd=[208, 102], hg=[206, 100], cg=[158, 126])), 2, 3, "u t20")
x("Bâton au-dessus de la tête", "Stab über den Kopf", "Allongé, montez le bâton à deux mains au-dessus de la tête.", "Führen Sie im Liegen den Stab mit beiden Händen über den Kopf.",
  C(DOS, dict(m=[134, 214]), dict(m=[52, 214]), ba=1, acc=[["baton"]]), 3, 10)
x("Bâton sur le côté", "Stab zur Seite", "Tenez le bâton et poussez-le sur le côté pour lever le bras.", "Halten Sie den Stab und schieben Sie ihn zur Seite, um den Arm zu heben.",
  F(FDE, dict(hg=[162, 154], hd=[238, 154]), dict(hg=[206, 140], hd=[288, 106]), acc=[["baton"]]), 3, 10, "u")
x("Pousser au-dessus de la tête", "Über Kopf drücken", "Assis, poussez les mains vers le plafond puis redescendez aux épaules.", "Drücken Sie im Sitzen die Hände zur Decke und senken Sie sie zu den Schultern.",
  F(FAS, dict(hg=[152, 108], cg=[150, 146], hd=[248, 108], cd=[250, 146]), dict(hg=[164, 56], cg=[156, 92], hd=[236, 56], cd=[244, 92]), acc=[CF]), 3, 10, "c e")
x("Bras en Y", "Arme zum Y", "Montez les deux bras en diagonale, pouces vers le haut.", "Heben Sie beide Arme schräg nach oben, die Daumen zeigen nach oben.",
  F(FDE, None, dict(hg=[132, 24], hd=[268, 24])), 3, 10, "e c")
x("Ange contre le mur", "Engel an der Wand", "Dos au mur, faites glisser les bras vers le haut puis vers le bas.", "Mit dem Rücken an der Wand: schieben Sie die Arme nach oben und wieder nach unten.",
  F(FDE, dict(hg=[132, 66], cg=[136, 104], hd=[268, 66], cd=[264, 104]), dict(hg=[150, 12], cg=[146, 48], hd=[250, 12], cd=[254, 48])), 3, 10)
x("Pompe à genoux", "Liegestütz auf den Knien", "Sur les genoux, descendez la poitrine vers le sol puis repoussez.", "Senken Sie auf den Knien die Brust zum Boden und drücken Sie sich hoch.",
  C(QUA, dict(s=[250, 208], h=[176, 234], ka=[118, 272], kb=[124, 272], fa=[62, 250], fb=[68, 250], pa=-120, pb=-120, m=[258, 280]), dict(s=[256, 248], h=[178, 256], ka=[118, 272], kb=[124, 272], fa=[62, 250], fb=[68, 250], pa=-120, pb=-120, m=[258, 281], ca=[222, 232], cb=[226, 236])), 3, 8)
x("Rotation du bras sur le côté", "Armdrehung in Seitenlage", "Allongé sur le côté, coude contre le corps, levez la main vers le plafond.", "In Seitenlage, Ellbogen am Körper: heben Sie die Hand zur Decke.",
  C(FLA, dict(ca=[128, 246], m=[150, 278], mb=[52, 282], cb=[78, 284]), dict(ca=[128, 246], m=[140, 206], mb=[52, 282], cb=[78, 284]), visage=0), 3, 12, "u c")
x("Bras en arrière", "Arm nach hinten", "Poussez le bras tendu vers l'arrière, sans pencher le buste.", "Führen Sie den gestreckten Arm nach hinten, ohne den Oberkörper zu neigen.",
  C(DEB, None, dict(m=[146, 116], mb=[206, 140])), 3, 12, "u e c")
x("Pousser le mur sur le côté", "Seitlich gegen die Wand drücken", "Coude contre le corps, poussez le dos de la main contre le mur sans bouger.", "Ellbogen am Körper: drücken Sie den Handrücken gegen die Wand, ohne Bewegung.",
  F(FDE, dict(cd=[240, 120], hd=[274, 122]), dict(b=[202, 160], cd=[242, 120], hd=[276, 122]), acc=[["mur", 284]]), 3, 5, "u t5")

# ============================================================ COUDE ET MAIN (18)
OUV = dict(d=[1, 1, 1, 1], e=5)
x = zone("Coude et main")
x("Plier le coude", "Ellbogen beugen", "Pliez le coude pour amener la main à l'épaule, puis redescendez lentement.", "Beugen Sie den Ellbogen, führen Sie die Hand zur Schulter und senken Sie sie langsam.",
  C(DEB, None, dict(m=[228, 76])), 3, 12, "u e c")
x("Tendre le coude", "Ellbogen strecken", "Coude près du corps, tendez l'avant-bras vers le bas.", "Ellbogen am Körper: strecken Sie den Unterarm nach unten.",
  C(DEB, dict(ca=[184, 102], m=[222, 94]), dict(ca=[184, 102], m=[200, 138])), 3, 12, "u e c")
x("Tourner la paume", "Handfläche drehen", "Coude plié, tournez la paume vers le plafond, puis vers le sol.", "Ellbogen gebeugt: drehen Sie die Handfläche nach oben und dann nach unten.",
  G("main", dict(OUV, la=1), dict(OUV, la=-1)), 3, 12, "u c")
x("Plier le poignet", "Handgelenk beugen", "Avant-bras posé, laissez descendre la main puis remontez.", "Unterarm aufgelegt: lassen Sie die Hand sinken und heben Sie sie wieder.",
  G("poignet", dict(an=0, cu=.1), dict(an=52, cu=.1), acc=[["table", -10, 200, 190]]), 3, 12, "u c")
x("Relever le poignet", "Handgelenk strecken", "Avant-bras posé, relevez le dos de la main vers vous.", "Unterarm aufgelegt: ziehen Sie den Handrücken zu sich.",
  G("poignet", dict(an=0, cu=.1), dict(an=-50, cu=.15), acc=[["table", -10, 200, 190]]), 3, 12, "u c")
x("Poignet de droite à gauche", "Handgelenk seitlich bewegen", "Main à plat, déplacez-la d'un côté puis de l'autre sans bouger l'avant-bras.", "Hand flach: bewegen Sie sie zur einen und zur anderen Seite, der Unterarm bleibt ruhig.",
  G("main", dict(OUV, inc=-22), dict(OUV, inc=26)), 2, 12, "u")
x("Ouvrir et fermer la main", "Hand öffnen und schließen", "Ouvrez grand la main, puis fermez le poing sans serrer fort.", "Öffnen Sie die Hand weit und schließen Sie sie locker zur Faust.",
  G("main", dict(OUV, pt=[-78, -84]), dict(d=[.34, .34, .34, .34], e=0, pt=[-8, -46])), 3, 12, "u")
x("Écarter les doigts", "Finger spreizen", "Écartez les doigts le plus possible, puis resserrez-les.", "Spreizen Sie die Finger so weit wie möglich und schließen Sie sie wieder.",
  G("main", dict(d=[1, 1, 1, 1], e=1, pt=[-60, -92]), dict(d=[1, 1, 1, 1], e=15, pt=[-92, -62])), 3, 12, "u e")
x("Pouce vers le petit doigt", "Daumen zum kleinen Finger", "Touchez le bout de chaque doigt avec le pouce, l'un après l'autre.", "Berühren Sie mit dem Daumen nacheinander jede Fingerspitze.",
  G("main", dict(OUV, pt=[-78, -84]), dict(d=[1, 1, .9, .5], e=5, pt=[28, -92])), 3, 8, "u")
x("Doigts en crochet", "Hakenfaust", "Pliez le bout des doigts en crochet, puis tendez-les.", "Beugen Sie die Fingerspitzen zum Haken und strecken Sie sie wieder.",
  G("poignet", dict(cu=0), dict(cu=.8)), 3, 12, "u")
x("Serrer une balle", "Ball drücken", "Serrez la balle dans la main, puis relâchez lentement.", "Drücken Sie den Ball in der Hand und lassen Sie langsam los.",
  G("poignet", dict(cu=.62), dict(cu=.8), acc=[["balle", 278, 206, 26]]), 3, 10, "u t3")
x("Serrer une serviette", "Handtuch drücken", "Enroulez une serviette et serrez-la à pleine main.", "Rollen Sie ein Handtuch und drücken Sie es mit der ganzen Hand.",
  G("poignet", dict(cu=.7), dict(cu=.95), acc=[["coussin", 246, 192, 74, 34]]), 3, 8, "u t5")
x("Descente lente du poignet", "Handgelenk langsam senken", "Montez la main avec l'aide de l'autre, puis freinez la descente.", "Heben Sie die Hand mit Hilfe der anderen und bremsen Sie das Absenken.",
  G("poignet", dict(an=-46, cu=.85), dict(an=42, cu=.85), acc=[["table", -10, 200, 190]]), 3, 12, "u c")
x("Étirement de l'avant-bras, paume devant", "Unterarm dehnen, Handfläche vorn", "Bras tendu, ramenez les doigts vers vous jusqu'à sentir l'étirement.", "Arm gestreckt: ziehen Sie die Finger zu sich, bis Sie die Dehnung spüren.",
  G("poignet", dict(an=-20, cu=0), dict(an=-78, cu=-.05)), 2, 3, "u t20")
x("Étirement de l'avant-bras, dos de la main", "Unterarm dehnen, Handrücken", "Bras tendu, laissez pendre la main et ramenez-la vers vous.", "Arm gestreckt: lassen Sie die Hand hängen und ziehen Sie sie zu sich.",
  G("poignet", dict(an=20, cu=.05), dict(an=76, cu=.05)), 2, 3, "u t20")
x("Écarter le pouce", "Daumen abspreizen", "Main à plat, écartez le pouce, puis ramenez-le contre l'index.", "Hand flach: spreizen Sie den Daumen ab und führen Sie ihn zum Zeigefinger zurück.",
  G("main", dict(OUV, pt=[-52, -98]), dict(OUV, pt=[-98, -50])), 3, 12, "u e")
x("Pince pouce et index", "Spitzgriff", "Pincez le pouce et l'index pour former un rond, puis ouvrez.", "Führen Sie Daumen und Zeigefinger zu einem Kreis zusammen und öffnen Sie wieder.",
  G("main", dict(OUV, pt=[-78, -84]), dict(d=[.62, 1, 1, 1], e=5, pt=[-34, -112])), 3, 10, "u t3")
x("Lever les doigts de la table", "Finger vom Tisch heben", "Main à plat sur la table, levez les doigts sans lever la paume.", "Hand flach auf dem Tisch: heben Sie die Finger, die Handfläche bleibt liegen.",
  G("poignet", dict(cu=0), dict(cu=-.34), acc=[["table", 0, 196, 380]]), 3, 10, "u")

# ============================================================ DOS (24)
x = zone("Dos")
PLA = dict(s=[262, 222], h=[182, 246], fa=[60, 274], fb=[66, 274], m=[286, 282], ca=[258, 280], mb=[292, 283], cb=[264, 281], pa=75, pb=75)
x("Planche", "Unterarmstütz", "En appui sur les avant-bras et les pieds, gardez le corps bien droit.", "Auf Unterarmen und Füßen: halten Sie den Körper ganz gerade.",
  C(PLA, dict(h=[182, 262], s=[258, 238]), None), 3, 3, "t20")
x("Planche sur les genoux", "Unterarmstütz auf den Knien", "En appui sur les avant-bras et les genoux, serrez le ventre.", "Auf Unterarmen und Knien: spannen Sie den Bauch an.",
  C(PLA, dict(s=[252, 232], h=[170, 262], ka=[108, 274], kb=[114, 274], fa=[52, 256], fb=[58, 256], pa=-120, pb=-120), dict(s=[254, 222], h=[172, 244], ka=[108, 272], kb=[114, 272], fa=[52, 256], fb=[58, 256], pa=-120, pb=-120)), 3, 3, "t20")
x("Bras et jambe opposés", "Arm und Bein diagonal strecken", "À quatre pattes, tendez un bras devant et la jambe opposée derrière.", "Im Vierfüßlerstand: strecken Sie einen Arm nach vorne und das andere Bein nach hinten.",
  C(QUA, dict(mb=[260, 277]), dict(m=[322, 184], mb=[260, 277], ka=[104, 198], fa=[42, 194], pa=100)), 3, 8, "u t5")
x("Dos rond, dos creux", "Katze und Kuh", "À quatre pattes, arrondissez le dos, puis creusez-le doucement.", "Im Vierfüßlerstand: machen Sie den Rücken rund und dann sanft hohl.",
  C(QUA, dict(co=13, te=-22), dict(co=-24, te=30)), 2, 10)
x("Relevé de buste", "Kleiner Bauchheber", "Allongé, genoux pliés, décollez les épaules en soufflant.", "In Rückenlage, Knie gebeugt: heben Sie die Schultern beim Ausatmen.",
  C(DOS, dict(m=[166, 262]), dict(s=[104, 236], m=[178, 226], te=12)), 3, 10)
x("Bascule du bassin", "Becken kippen", "Allongé, plaquez le bas du dos au sol, puis relâchez.", "In Rückenlage: drücken Sie den unteren Rücken auf den Boden und lassen Sie los.",
  C(DOS, dict(co=9, h=[180, 274]), dict(co=-3, h=[178, 264])), 3, 12, "t3")
x("Genoux à la poitrine", "Knie zur Brust", "Allongé, ramenez les deux genoux vers la poitrine avec les mains.", "In Rückenlage: ziehen Sie beide Knie mit den Händen zur Brust.",
  C(DOS, None, dict(ka=[136, 224], kb=[142, 226], fa=[192, 204], fb=[198, 208], m=[146, 214], ca=[116, 240])), 2, 5, "t15")
x("Genoux d'un côté à l'autre", "Knie zur Seite kippen", "Allongé, laissez tomber les genoux d'un côté, puis de l'autre.", "In Rückenlage: lassen Sie die Knie zur einen und dann zur anderen Seite sinken.",
  C(DOS, dict(ka=[218, 220], kb=[224, 221], m=[72, 284], mb=[80, 286]), dict(ka=[232, 270], kb=[230, 262], fa=[272, 280], fb=[276, 276], m=[72, 284], mb=[80, 286])), 2, 10)
x("Se redresser à plat ventre", "Oberkörper in Bauchlage heben", "À plat ventre, poussez sur les mains pour redresser le buste.", "In Bauchlage: drücken Sie sich mit den Händen hoch und heben Sie den Oberkörper.",
  C(VEN, dict(m=[74, 282]), dict(s=[112, 218], m=[84, 282])  , visage=-1, ba=1), 3, 10)
x("Superman", "Superman", "À plat ventre, décollez les bras et les jambes, regard vers le sol.", "In Bauchlage: heben Sie Arme und Beine leicht, der Blick geht zum Boden.",
  C(VEN, dict(m=[32, 280]), dict(s=[98, 256], m=[30, 238], fa=[306, 250], fb=[304, 254]), visage=-1), 3, 8, "t5")
x("Position de l'enfant", "Kindhaltung", "Asseyez-vous sur les talons et allongez les bras loin devant.", "Setzen Sie sich auf die Fersen und strecken Sie die Arme weit nach vorne.",
  C(QUA, dict(m=[258, 278]), dict(h=[126, 236], s=[208, 256], ka=[176, 276], kb=[182, 276], fa=[112, 280], fb=[118, 280], m=[284, 282], te=12)), 2, 3, "t20")
x("Enrouler le dos debout", "Rücken im Stehen abrollen", "Enroulez le dos vertèbre par vertèbre, les bras relâchés.", "Rollen Sie den Rücken Wirbel für Wirbel ab, die Arme hängen locker.",
  C(DEB, dict(h=[190, 150]), dict(s=[238, 198], h=[176, 150], co=-16, fa=[204, 278], fb=[192, 278], m=[244, 268], te=16)), 2, 8)
x("Pencher le buste, dos droit", "Oberkörper vorneigen, Rücken gerade", "Reculez les fesses et penchez le buste en gardant le dos droit.", "Schieben Sie das Gesäß zurück und neigen Sie den Oberkörper mit geradem Rücken.",
  C(DEB, dict(m=[206, 138]), dict(s=[244, 118], h=[172, 162], fa=[204, 278], fb=[192, 278], m=[238, 190])), 3, 10, "c")
x("Se cambrer debout", "Im Stehen zurückbeugen", "Mains sur les reins, penchez le buste doucement en arrière.", "Hände auf den unteren Rücken: beugen Sie den Oberkörper sanft nach hinten.",
  C(DEB, dict(m=[180, 140], ca=[160, 108]), dict(s=[172, 70], h=[200, 150], m=[182, 142], ca=[146, 116], te=-8)), 2, 10)
x("Pencher le buste sur le côté", "Oberkörper zur Seite neigen", "Faites glisser la main le long de la jambe, sans avancer le buste.", "Lassen Sie die Hand am Bein nach unten gleiten, ohne sich nach vorne zu beugen.",
  F(FDE, None, dict(ti=22, hg=[196, 160], hd=[268, 178])), 2, 10, "u")
x("Tourner le buste assis", "Oberkörper im Sitzen drehen", "Bras croisés, tournez les épaules d'un côté, puis de l'autre.", "Arme verschränkt: drehen Sie die Schultern zur einen und zur anderen Seite.",
  F(FAS, dict(tr=-1, hg=[214, 158], cg=[168, 172], hd=[178, 156], cd=[226, 172]), dict(tr=1, hg=[222, 158], cg=[174, 172], hd=[186, 156], cd=[232, 172]), acc=[CF]), 2, 10)
x("Gainage sur le côté", "Seitstütz", "En appui sur l'avant-bras, décollez le bassin et restez aligné.", "Auf dem Unterarm: heben Sie das Becken und bleiben Sie in einer Linie.",
  C(FLA, dict(s=[104, 226], h=[184, 266], ca=[100, 278], m=[136, 282], mb=[176, 246], cb=[140, 226], fa=[306, 272], fb=[306, 279]), dict(s=[102, 212], h=[182, 236], ca=[100, 276], m=[136, 281], mb=[172, 216], cb=[136, 196], fa=[306, 268], fb=[306, 278]), visage=0), 3, 3, "u t15")
x("Scarabée", "Käfer", "Allongé, éloignez un bras et la jambe opposée sans creuser le dos.", "In Rückenlage: strecken Sie einen Arm und das andere Bein, ohne ins Hohlkreuz zu gehen.",
  C(DOS, dict(m=[98, 200], mb=[108, 200], ka=[184, 208], fa=[246, 214], kb=[190, 208], fb=[252, 216]), dict(m=[34, 236], mb=[108, 200], ka=[238, 246], fa=[298, 254], kb=[190, 208], fb=[252, 216]), ba=1), 3, 8, "u")
x("Dos contre le mur", "Rücken an die Wand", "Debout contre un mur, plaquez le bas du dos, puis relâchez.", "Stehen Sie an der Wand, drücken Sie den unteren Rücken an und lassen Sie los.",
  C(DEB, dict(s=[194, 65], h=[194, 150], co=8, fa=[216, 278], fb=[208, 278]), dict(s=[194, 65], h=[193, 150], co=-3, fa=[216, 278], fb=[208, 278]), acc=[["mur", 160]]), 3, 10, "t5")
x("Se pencher en avant assis", "Im Sitzen nach vorne beugen", "Assis, laissez descendre le buste entre les genoux, puis remontez.", "Lassen Sie im Sitzen den Oberkörper zwischen die Knie sinken und richten Sie sich auf.",
  C(ASS, None, dict(s=[222, 172], m=[238, 246], co=-12, te=18), acc=[CH]), 2, 8)
x("Lever la jambe à plat ventre", "Bein in Bauchlage heben", "À plat ventre, levez une jambe tendue sans décoller le bassin.", "In Bauchlage: heben Sie ein gestrecktes Bein, das Becken bleibt liegen.",
  C(VEN, None, dict(fa=[302, 234]), visage=-1), 3, 10, "u")
x("Soulever un objet", "Gegenstand anheben", "Pliez les genoux, gardez l'objet près de vous et le dos droit.", "Beugen Sie die Knie, halten Sie den Gegenstand nah am Körper und den Rücken gerade.",
  C(DEB, dict(s=[214, 150], h=[156, 210], fa=[205, 278], fb=[193, 278], m=[232, 218]), dict(h=[196, 150], s=[196, 65], fa=[205, 278], fb=[193, 278], m=[228, 122]), acc=[["caisse"]]), 3, 8, "c")
x("Bascule du bassin assis", "Becken im Sitzen kippen", "Assis, arrondissez le bas du dos, puis redressez-vous bien droit.", "Machen Sie im Sitzen den unteren Rücken rund und richten Sie sich wieder auf.",
  C(ASS, dict(co=-13, s=[162, 140], te=10), dict(co=6, s=[156, 128]), acc=[CH]), 2, 12)
x("Planche, une jambe levée", "Unterarmstütz mit Beinheben", "En planche, décollez un pied sans bouger le bassin.", "Im Unterarmstütz: heben Sie einen Fuß, das Becken bleibt ruhig.",
  C(PLA, None, dict(fa=[58, 240])), 3, 6, "u")

# ============================================================ HANCHE (20)
x = zone("Hanche")
x("Pont fessier", "Brücke", "Poussez dans les talons et montez le bassin, puis redescendez.", "Drücken Sie die Fersen in den Boden, heben Sie das Becken und senken Sie es wieder.",
  C(DOS, None, dict(h=[169, 230], te=27), ba=1), 3, 12, "e")
x("Pont sur une jambe", "Brücke auf einem Bein", "Montez le bassin sur une jambe, l'autre jambe reste tendue.", "Heben Sie das Becken auf einem Bein, das andere bleibt gestreckt.",
  C(DOS, dict(fa=[292, 236], ka=[236, 252]), dict(h=[169, 230], te=27, fa=[284, 176], ka=[227, 202]), ba=1), 3, 8, "u")
x("Un genou à la poitrine", "Ein Knie zur Brust", "Allongé, ramenez un genou vers la poitrine et tenez.", "In Rückenlage: ziehen Sie ein Knie zur Brust und halten Sie es.",
  C(DOS, dict(m=[168, 270]), dict(ka=[138, 222], fa=[196, 208], m=[150, 214], ca=[118, 240])), 2, 5, "u t15")
x("Écarter la jambe debout", "Bein seitlich heben", "Debout, écartez la jambe tendue sur le côté, buste droit.", "Heben Sie im Stehen das gestreckte Bein zur Seite, der Oberkörper bleibt gerade.",
  F(FDE, None, dict(fd=[274, 254])), 3, 12, "u e")
x("Jambe en arrière debout", "Bein nach hinten führen", "Debout, tendez la jambe vers l'arrière sans cambrer le dos.", "Führen Sie im Stehen das gestreckte Bein nach hinten, ohne ins Hohlkreuz zu gehen.",
  C(DEB, dict(m=[250, 112]), dict(s=[202, 66], fa=[136, 262], m=[254, 112], pa=60)), 3, 12, "u e")
x("Coquillage", "Muschel", "Sur le côté, pieds joints, ouvrez le genou du dessus.", "In Seitenlage, Füße zusammen: öffnen Sie das obere Knie.",
  C(FLA, dict(ka=[236, 252], fa=[276, 274], kb=[238, 270], fb=[278, 280], mb=[48, 284], cb=[76, 286]), dict(ka=[226, 208], fa=[274, 268], kb=[238, 270], fb=[278, 280], mb=[48, 284], cb=[76, 286]), visage=0), 3, 12, "u e")
x("Lever la jambe sur le côté", "Bein in Seitenlage heben", "Allongé sur le côté, levez la jambe tendue du dessus.", "In Seitenlage: heben Sie das obere gestreckte Bein.",
  C(FLA, dict(mb=[48, 284], cb=[76, 286]), dict(fa=[292, 204], mb=[48, 284], cb=[76, 286]), visage=0), 3, 12, "u e")
x("Étirement de l'avant de la hanche", "Hüftbeuger dehnen", "Un genou au sol, avancez le bassin sans cambrer le dos.", "Ein Knie am Boden: schieben Sie das Becken nach vorne, ohne ins Hohlkreuz zu gehen.",
  C(SER, None, dict(s=[204, 128], h=[202, 212], ka=[262, 216], fa=[250, 278], m=[238, 194])), 2, 3, "u t20")
x("Serrer un coussin entre les genoux", "Kissen zwischen den Knien drücken", "Assis, serrez le coussin entre les genoux et tenez.", "Drücken Sie im Sitzen das Kissen zwischen den Knien und halten Sie.",
  F(FAS, dict(kg=[172, 228], kd=[228, 228], fg=[174, 281], fd=[226, 281]), dict(kg=[177, 228], kd=[223, 228], fg=[176, 281], fd=[224, 281]), acc=[CF, ["coussin", 182, 214, 36, 30]]), 3, 10, "t5")
x("Écarter les genoux", "Knie auseinander drücken", "Assis, écartez les genoux contre l'élastique, puis revenez.", "Drücken Sie im Sitzen die Knie gegen das Band auseinander und kommen Sie zurück.",
  F(FAS, None, dict(kg=[152, 230], kd=[248, 230], fg=[166, 281], fd=[234, 281]), acc=[CF]), 3, 12, "e")
x("Lever le genou assis", "Knie im Sitzen heben", "Assis bien droit, levez un genou, puis reposez le pied.", "Heben Sie im aufrechten Sitz ein Knie und stellen Sie den Fuß wieder ab.",
  C(ASS, None, dict(ka=[218, 184], fa=[228, 246]), acc=[CH]), 3, 12, "u e")
x("Pied vers l'extérieur assis", "Fuß im Sitzen nach außen", "Assis, gardez le genou en place et écartez le pied.", "Das Knie bleibt im Sitzen an Ort und Stelle, führen Sie den Fuß nach außen.",
  F(FAS, None, dict(fd=[262, 264]), acc=[CF]), 3, 12, "u e")
x("Étirement du fessier assis", "Gesäß im Sitzen dehnen", "Cheville posée sur le genou, penchez le buste en avant.", "Legen Sie den Knöchel auf das Knie und neigen Sie den Oberkörper nach vorne.",
  C(ASS, dict(ka=[196, 208], fa=[232, 204], pa=-20, m=[204, 198]), dict(s=[182, 140], ka=[196, 208], fa=[232, 204], pa=-20, m=[222, 196]), acc=[CH]), 2, 3, "u t20")
x("Étirement du fessier allongé", "Gesäß im Liegen dehnen", "Allongé, cheville sur l'autre genou, ramenez la cuisse vers vous.", "In Rückenlage, Knöchel auf dem anderen Knie: ziehen Sie den Oberschenkel zu sich.",
  C(DOS, dict(ka=[190, 214], fa=[232, 216], pa=-40), dict(ka=[158, 204], fa=[206, 206], pa=-40, kb=[186, 208], fb=[246, 226], m=[176, 226], ca=[126, 236])), 2, 3, "u t20")
x("Papillon", "Schmetterling", "Assis au sol, pieds joints, laissez descendre les genoux.", "Im Sitzen am Boden, Füße zusammen: lassen Sie die Knie sinken.",
  F(dict(b=[200, 250], hg=[188, 270], hd=[212, 270]), dict(kg=[150, 232], kd=[250, 232], fg=[190, 276], fd=[210, 276]), dict(kg=[136, 262], kd=[264, 262], fg=[190, 276], fd=[210, 276])), 2, 3, "t20")
x("Grand pas sur le côté", "Großer Seitschritt", "Faites un grand pas sur le côté et pliez le genou.", "Machen Sie einen großen Schritt zur Seite und beugen Sie das Knie.",
  F(FDE, dict(hg=[186, 118], cg=[162, 122], hd=[214, 118], cd=[238, 122]), dict(b=[232, 188], kd=[272, 226], fd=[262, 280], kg=[194, 234], fg=[158, 280], hg=[218, 146], cg=[194, 150], hd=[246, 146], cd=[270, 150])), 3, 8, "u c")
x("Talon vers le plafond", "Ferse zur Decke", "À quatre pattes, genou plié, poussez le talon vers le plafond.", "Im Vierfüßlerstand, Knie gebeugt: drücken Sie die Ferse zur Decke.",
  C(QUA, None, dict(ka=[104, 196], fa=[100, 134], pa=-160)), 3, 12, "u")
x("Cercles de hanche", "Hüfte kreisen", "Debout, faites tourner le bassin en cercles lents.", "Kreisen Sie im Stehen langsam mit dem Becken.",
  F(FDE, dict(b=[186, 160], ti=9, hg=[164, 150], cg=[136, 124], hd=[214, 150], cd=[250, 122], fg=[178, 280], fd=[222, 280]), dict(b=[214, 160], ti=-9, hg=[186, 150], cg=[150, 122], hd=[236, 150], cd=[264, 124], fg=[178, 280], fd=[222, 280])), 2, 10)
x("Étirement de l'arrière de la cuisse", "Oberschenkelrückseite dehnen", "Allongé, montez la jambe tendue à l'aide d'une serviette.", "Ziehen Sie in Rückenlage das gestreckte Bein mit einem Handtuch hoch.",
  C(DOS, dict(fa=[298, 226], m=[158, 224]), dict(fa=[214, 148], m=[152, 214]), acc=[["lien", "m", "fa"]]), 2, 3, "u t20")
x("Monter le genou debout", "Knie im Stehen heben", "Debout, montez le genou à la hauteur de la hanche.", "Heben Sie im Stehen das Knie auf Hüfthöhe.",
  C(DEB, dict(m=[250, 110]), dict(ka=[256, 158], fa=[250, 222], m=[250, 110])), 3, 12, "u e")

# ============================================================ GENOU (18)
x = zone("Genou")
AD_A = dict(s=[186, 145], h=[150, 222], fa=[205, 278], fb=[192, 278], m=[254, 162])
AD_B = dict(s=[205, 65], h=[200, 150], fa=[205, 278], fb=[192, 278], m=[270, 92])
x("Assis debout", "Vom Stuhl aufstehen", "Levez-vous sans vous aider des mains, puis redescendez doucement.", "Stehen Sie ohne Hilfe der Hände auf und setzen Sie sich langsam wieder hin.",
  C(AD_A, None, dict(AD_B), acc=[["chaise", 1]]), 3, 10, "c")
x("Extension du genou", "Knie strecken", "Assis, tendez la jambe, puis redescendez doucement.", "Strecken Sie im Sitzen das Bein und senken Sie es langsam wieder.",
  C(ASS, None, dict(fa=[287, 204]), acc=[CH]), 3, 15, "u e c")
x("Squat", "Kniebeuge", "Descendez les fesses en arrière, genoux au-dessus des pieds.", "Senken Sie das Gesäß nach hinten, die Knie bleiben über den Füßen.",
  C(AD_B, None, dict(s=[204, 130], h=[154, 202], m=[272, 142])), 3, 10, "c e")
x("Demi squat", "Halbe Kniebeuge", "Pliez les genoux à moitié, puis remontez sans bloquer.", "Beugen Sie die Knie zur Hälfte und kommen Sie hoch, ohne sie durchzudrücken.",
  C(AD_B, None, dict(s=[208, 96], h=[176, 175], m=[274, 116])), 3, 12, "c e")
x("Fente avant", "Ausfallschritt nach vorne", "Faites un grand pas devant et descendez le genou arrière.", "Machen Sie einen großen Schritt nach vorne und senken Sie das hintere Knie.",
  C(DEB, dict(s=[180, 65], h=[180, 150], fa=[188, 278], fb=[174, 278], m=[196, 134]), dict(s=[196, 117], h=[192, 202], fa=[262, 278], fb=[98, 274], m=[208, 186])), 3, 8, "u c")
x("Fente arrière", "Ausfallschritt nach hinten", "Reculez une jambe et descendez, le buste droit.", "Setzen Sie ein Bein nach hinten und senken Sie sich, der Oberkörper bleibt gerade.",
  C(DEB, dict(s=[232, 65], h=[232, 150], fa=[238, 278], fb=[226, 278], m=[246, 136]), dict(s=[202, 119], h=[196, 204], fa=[238, 278], ka=[250, 214], fb=[106, 274], kb=[164, 258], m=[214, 188])), 3, 8, "u c")
x("Talon vers les fesses debout", "Ferse zum Gesäß im Stehen", "Debout, pliez le genou pour monter le talon vers les fesses.", "Beugen Sie im Stehen das Knie und führen Sie die Ferse zum Gesäß.",
  C(DEB, dict(m=[250, 112]), dict(fa=[142, 208], m=[250, 112])), 3, 12, "u e")
x("Jambe tendue levée", "Gestrecktes Bein heben", "Allongé, levez la jambe tendue à la hauteur de l'autre genou.", "Heben Sie in Rückenlage das gestreckte Bein bis auf Höhe des anderen Knies.",
  C(DOS, dict(fa=[308, 276], pa=-80), dict(fa=[284, 198], pa=-125), ba=1), 3, 12, "u")
x("Écraser le coussin", "Kissen wegdrücken", "Jambe tendue, écrasez le coussin avec l'arrière du genou.", "Bein gestreckt: drücken Sie mit der Kniekehle auf das Kissen.",
  C(LON, dict(ka=[240, 254]), dict(ka=[244, 264], pa=-98), acc=[["coussin", 222, 266, 48, 24]]), 3, 10, "u t5")
x("Glisser le talon", "Ferse heranziehen", "Allongé, faites glisser le talon vers les fesses.", "Ziehen Sie in Rückenlage die Ferse am Boden zum Gesäß.",
  C(LON, None, dict(fa=[226, 278], pa=0)), 3, 12, "u")
x("Chaise contre le mur", "Wandsitz", "Dos au mur, descendez comme sur une chaise et tenez.", "Rücken an der Wand: gehen Sie wie auf einen Stuhl hinunter und halten Sie.",
  C(DEB, dict(s=[166, 92], h=[166, 177], fa=[218, 278], fb=[208, 278], m=[190, 156]), dict(s=[166, 129], h=[166, 214], fa=[232, 278], fb=[222, 278], m=[204, 192]), acc=[["mur", 132]]), 3, 3, "t20")
x("Monter une marche", "Stufe hochsteigen", "Montez sur la marche en poussant avec la jambe du dessus.", "Steigen Sie auf die Stufe und drücken Sie sich mit dem oberen Bein hoch.",
  C(DEB, dict(s=[184, 68], h=[172, 152], fa=[232, 246], fb=[164, 278], m=[196, 140]), dict(s=[232, 34], h=[228, 119], fa=[232, 246], fb=[222, 246], m=[242, 108]), acc=[["marche", 206, 258, 110]]), 3, 10, "u c")
x("Descendre une marche", "Stufe hinuntersteigen", "Descendez lentement un pied devant la marche, puis remontez.", "Setzen Sie einen Fuß langsam vor die Stufe und kommen Sie wieder hoch.",
  C(DEB, dict(s=[170, 34], h=[170, 119], fa=[176, 246], fb=[166, 246], m=[180, 108]), dict(s=[188, 62], h=[176, 146], fa=[228, 276], ka=[214, 206], fb=[166, 246], m=[232, 102]), acc=[["marche", 96, 258, 108]]), 3, 10, "u")
x("Assis debout sur une jambe", "Mit einem Bein aufstehen", "Levez-vous en poussant surtout sur une jambe.", "Stehen Sie auf und drücken Sie sich hauptsächlich mit einem Bein hoch.",
  C(AD_A, dict(fa=[252, 256], ka=[212, 206]), dict(AD_B, fa=[262, 246], ka=[236, 200]), acc=[["chaise", 1]]), 3, 6, "u")
x("Tendre le genou debout", "Knie im Stehen strecken", "Élastique derrière le genou, tendez la jambe sans à-coup.", "Band hinter dem Knie: strecken Sie das Bein ruhig durch.",
  C(DEB, dict(ka=[222, 206], m=[210, 138]), dict(ka=[199, 214], m=[208, 138]), acc=[["elastique", "ka", 370, 214]]), 3, 12, "u")
x("Plier le genou à plat ventre", "Knie in Bauchlage beugen", "À plat ventre, ramenez le talon vers les fesses.", "Ziehen Sie in Bauchlage die Ferse zum Gesäß.",
  C(VEN, dict(ka=[244, 272]), dict(ka=[244, 272], fa=[214, 214], pa=-160), visage=-1), 3, 12, "u e")
x("Étirement de l'avant de la cuisse", "Oberschenkelvorderseite dehnen", "Debout, tenez la cheville et ramenez le talon vers les fesses.", "Halten Sie im Stehen den Knöchel und ziehen Sie die Ferse zum Gesäß.",
  C(DEB, dict(ka=[204, 212], fa=[148, 238], m=[176, 140], mb=[254, 108]), dict(ka=[194, 214], fa=[150, 168], m=[150, 160], ca=[156, 112], mb=[254, 108], pa=-160)), 2, 3, "u t20")
x("Étirement de l'arrière de la cuisse assis", "Oberschenkelrückseite im Sitzen dehnen", "Assis, jambe tendue devant, penchez le buste, dos droit.", "Im Sitzen, Bein nach vorne gestreckt: neigen Sie den Oberkörper mit geradem Rücken.",
  C(ASS, dict(fa=[284, 264], pa=-60), dict(s=[196, 146], fa=[284, 264], pa=-60, m=[244, 206]), acc=[CH]), 2, 3, "u t20")

# ============================================================ CHEVILLE ET PIED (14)
x = zone("Cheville et pied")
SUR_POINTE = dict(s=[194, 46], h=[194, 131], fa=[197, 258], fb=[185, 258], pa=48, pb=48)
x("Sur la pointe des pieds", "Auf die Zehenspitzen", "Montez sur la pointe des pieds, puis redescendez lentement.", "Gehen Sie auf die Zehenspitzen und senken Sie die Fersen langsam.",
  C(DEB, dict(m=[250, 112], pa=6, pb=6), dict(SUR_POINTE, m=[250, 100])), 3, 15, "c")
x("Pointe sur un pied", "Zehenstand auf einem Bein", "Sur une jambe, montez sur la pointe, puis redescendez lentement.", "Gehen Sie auf einem Bein auf die Zehenspitze und senken Sie langsam.",
  C(DEB, dict(m=[250, 112], pa=6, kb=[202, 212], fb=[146, 232]), dict(SUR_POINTE, m=[250, 100], kb=[200, 194], fb=[144, 214])), 3, 10, "u c")
x("Descente du talon sur une marche", "Ferse an der Stufe senken", "Au bord d'une marche, laissez descendre le talon lentement.", "Lassen Sie an der Stufenkante die Ferse langsam sinken.",
  G("pied", dict(an=30), dict(an=-20), appui=1, acc=[["marche", 226, 282, 200]]), 3, 12, "u c")
x("Plier et tendre la cheville", "Fuß heben und senken", "Ramenez le pied vers vous, puis pointez-le.", "Ziehen Sie den Fuß zu sich und strecken Sie ihn dann.",
  G("pied", dict(an=36), dict(an=-24)), 3, 15, "u e")
x("Pousser l'élastique avec le pied", "Fuß gegen das Band drücken", "Pointez le pied contre l'élastique, puis revenez lentement.", "Strecken Sie den Fuß gegen das Band und kommen Sie langsam zurück.",
  G("pied", dict(an=-12), dict(an=36)), 3, 15, "u")
x("Pied vers l'intérieur", "Fuß nach innen", "Tournez la plante du pied vers l'intérieur, sans bouger le genou.", "Drehen Sie die Fußsohle nach innen, das Knie bleibt ruhig.",
  G("piedface", dict(inc=0), dict(inc=26)), 3, 12, "u e")
x("Pied vers l'extérieur", "Fuß nach außen", "Tournez la plante du pied vers l'extérieur, sans bouger le genou.", "Drehen Sie die Fußsohle nach außen, das Knie bleibt ruhig.",
  G("piedface", dict(inc=0), dict(inc=-22)), 3, 12, "u e")
x("Cercles de la cheville", "Fuß kreisen", "Dessinez de grands cercles avec le bout du pied.", "Zeichnen Sie mit der Fußspitze große Kreise.",
  G("piedface", dict(inc=-24, dx=-5), dict(inc=24, dx=5)), 2, 12, "u")
x("Étirement du mollet, jambe tendue", "Wade dehnen, Bein gestreckt", "Mains au mur, talon arrière au sol, avancez le bassin.", "Hände an der Wand, hintere Ferse am Boden: schieben Sie das Becken nach vorne.",
  C(DEB, dict(s=[208, 76], h=[178, 156], fa=[208, 278], fb=[108, 278], m=[276, 78]), dict(s=[232, 82], h=[196, 159], fa=[224, 278], fb=[108, 278], m=[290, 78]), acc=[["mur", 298]]), 2, 3, "u t20")
x("Étirement du mollet, genou plié", "Wade dehnen, Knie gebeugt", "Mains au mur, pliez les deux genoux, talons au sol.", "Hände an der Wand: beugen Sie beide Knie, die Fersen bleiben am Boden.",
  C(DEB, dict(s=[214, 84], h=[186, 164], fa=[230, 278], fb=[160, 278], m=[282, 88]), dict(s=[212, 106], h=[186, 187], fa=[230, 278], fb=[160, 278], m=[282, 104]), acc=[["mur", 290]]), 2, 3, "u t20")
x("Rouler une balle sous le pied", "Ball unter dem Fuß rollen", "Faites rouler la balle sous le pied, du talon aux orteils.", "Rollen Sie den Ball unter dem Fuß von der Ferse bis zu den Zehen.",
  G("pied", dict(an=-6, x=-34), dict(an=-6, x=20), acc=[["balle", 204, 263, 21]]), 2, 15, "u")
x("Ramasser une serviette", "Handtuch mit den Zehen greifen", "Attrapez la serviette avec les orteils et ramenez-la vers vous.", "Greifen Sie das Handtuch mit den Zehen und ziehen Sie es zu sich.",
  G("pied", dict(an=0, **{"or": -14}), dict(an=4, **{"or": 44}), acc=[["coussin", 222, 246, 150, 14]]), 3, 10, "u")
x("Lever les orteils", "Zehen heben", "Pied à plat, levez les orteils sans décoller la plante.", "Fuß flach: heben Sie die Zehen, die Fußsohle bleibt am Boden.",
  G("pied", dict(an=0, **{"or": 0}), dict(an=0, **{"or": -42}), acc=[["marche", 60, 244, 330]]), 3, 12, "u")
x("Genou vers le mur", "Knie zur Wand", "Pied à plat, avancez le genou vers le mur sans lever le talon.", "Fuß flach: schieben Sie das Knie zur Wand, ohne die Ferse zu heben.",
  C(SER, dict(s=[176, 122], h=[176, 206], ka=[230, 212], fa=[232, 278], m=[250, 178]), dict(s=[196, 124], h=[196, 208], ka=[262, 216], fa=[232, 278], kb=[186, 274], m=[262, 180]), acc=[["mur", 280]]), 3, 10, "u")

# ============================================================ ÉQUILIBRE (12)
x = zone("Équilibre")
BR = dict(hg=[112, 118], hd=[288, 118])
x("Équilibre sur une jambe", "Einbeinstand", "Tenez sur une jambe, près d'un appui en cas de besoin.", "Stehen Sie auf einem Bein, mit einer Stütze in der Nähe.",
  C(DEB, dict(m=[262, 92]), dict(ka=[254, 172], fa=[246, 236], m=[268, 78])), 3, 3, "u t20")
x("Une jambe, yeux fermés", "Einbeinstand mit geschlossenen Augen", "Tenez sur une jambe, fermez les yeux, avec un appui tout près.", "Stehen Sie auf einem Bein, schließen Sie die Augen, mit einer Stütze direkt daneben.",
  F(FDE, BR, dict(BR, kd=[226, 206], fd=[214, 246], ti=-2)), 3, 3, "u t10")
x("Pieds l'un devant l'autre", "Tandemstand", "Placez un pied juste devant l'autre et restez stable.", "Stellen Sie einen Fuß direkt vor den anderen und bleiben Sie stabil.",
  C(DEB, dict(m=[250, 100]), dict(fa=[222, 278], fb=[178, 278], m=[262, 92])), 3, 3, "u t20")
x("Marcher sur une ligne", "Auf einer Linie gehen", "Marchez en posant le talon juste devant les orteils.", "Gehen Sie, indem Sie die Ferse direkt vor die Zehen setzen.",
  F(FDE, dict(BR, fg=[194, 280], fd=[204, 262], kd=[222, 214]), dict(BR, fg=[196, 262], kg=[178, 214], fd=[206, 280])), 3, 10)
x("Marcher sur place", "Auf der Stelle gehen", "Montez les genoux l'un après l'autre, sans vous presser.", "Heben Sie abwechselnd die Knie, ohne Eile.",
  F(FDE, dict(kd=[220, 196], fd=[218, 240], hg=[166, 112], cg=[150, 124]), dict(kg=[180, 196], fg=[182, 240], hd=[234, 112], cd=[250, 124])), 3, 20)
x("Cigogne, bras levés", "Storch mit erhobenen Armen", "Sur une jambe, levez les deux bras au-dessus de la tête.", "Heben Sie auf einem Bein beide Arme über den Kopf.",
  F(FDE, dict(kd=[238, 210], fd=[206, 220]), dict(kd=[246, 206], fd=[206, 216], hg=[176, 14], hd=[224, 14])), 3, 5, "u t10")
x("Poids d'un pied à l'autre", "Gewicht seitlich verlagern", "Pieds écartés, passez doucement le poids d'un pied à l'autre.", "Füße auseinander: verlagern Sie das Gewicht langsam von einem Fuß auf den anderen.",
  F(FDE, dict(b=[182, 164], fg=[160, 280], fd=[240, 280]), dict(b=[218, 164], fg=[160, 280], fd=[240, 280], hg=[176, 158], hd=[260, 158])), 3, 12)
x("Poids d'avant en arrière", "Gewicht vor und zurück", "Balancez le poids vers les orteils, puis vers les talons.", "Verlagern Sie das Gewicht zu den Zehen und dann zu den Fersen.",
  C(DEB, dict(s=[182, 66], h=[188, 150]), dict(s=[218, 66], h=[208, 150], m=[226, 140])), 3, 12)
x("Avion", "Flieger", "Sur une jambe, penchez le buste et tendez l'autre jambe derrière.", "Neigen Sie auf einem Bein den Oberkörper und strecken Sie das andere Bein nach hinten.",
  C(DEB, dict(m=[250, 112]), dict(s=[262, 122], h=[184, 150], fa=[60, 170], ka=[122, 160], fb=[196, 278], pa=110, m=[318, 160], te=-20)), 3, 5, "u t5")
x("Pas croisés", "Überkreuzschritte", "Marchez sur le côté en croisant un pied devant l'autre.", "Gehen Sie seitwärts und kreuzen Sie dabei einen Fuß vor den anderen.",
  F(FDE, dict(BR, fg=[172, 280], fd=[232, 280]), dict(BR, kg=[212, 220], fg=[238, 280], fd=[208, 280])), 3, 10)
x("Enjamber un obstacle", "Hindernis übersteigen", "Passez le pied par-dessus l'obstacle, puis revenez.", "Heben Sie den Fuß über das Hindernis und kommen Sie zurück.",
  C(DEB, dict(m=[250, 104]), dict(ka=[250, 176], fa=[282, 232], s=[192, 65], m=[258, 96]), acc=[["coussin", 236, 262, 26, 28]]), 3, 10, "u")
x("Équilibre sur un coussin", "Gleichgewicht auf einem Kissen", "Debout sur un coussin, gardez l'équilibre, près d'un appui.", "Stehen Sie auf einem Kissen und halten Sie das Gleichgewicht, mit einer Stütze in der Nähe.",
  F(dict(b=[200, 146], fg=[184, 266], fd=[216, 266], hg=[120, 110], hd=[280, 110]), dict(ti=-4), dict(ti=4, hg=[118, 98], hd=[282, 120]), acc=[["coussin", 152, 268, 96, 23]]), 3, 3, "t30")

# ============================================================ RESPIRATION (10)
x = zone("Respiration")
x("Respirer par le ventre allongé", "Bauchatmung im Liegen", "Gonflez le ventre en inspirant par le nez, soufflez par la bouche.", "Atmen Sie durch die Nase in den Bauch und durch den Mund wieder aus.",
  C(DOS, dict(m=[142, 250], v=2), dict(m=[142, 238], v=15)), 2, 10)
x("Respirer par le ventre assis", "Bauchatmung im Sitzen", "Main sur le ventre, sentez-le se gonfler puis se dégonfler.", "Hand auf dem Bauch: spüren Sie, wie er sich hebt und senkt.",
  C(ASS, dict(m=[182, 180], ca=[150, 176], v=1), dict(m=[192, 180], ca=[152, 176], v=13), acc=[CH]), 2, 10)
x("Ouvrir les côtes", "Rippen weiten", "Mains sur les côtes, écartez-les en inspirant.", "Hände auf den Rippen: weiten Sie sie beim Einatmen.",
  F(FAS, dict(hg=[182, 166], cg=[140, 172], hd=[218, 166], cd=[260, 172], v=0), dict(hg=[174, 164], cg=[132, 166], hd=[226, 164], cd=[268, 166], v=7), acc=[CF]), 2, 10)
x("Souffler lèvres pincées", "Lippenbremse", "Inspirez par le nez, puis soufflez longtemps, lèvres pincées.", "Atmen Sie durch die Nase ein und lange mit gespitzten Lippen aus.",
  C(ASS, dict(s=[153, 128], v=8), dict(s=[164, 134], v=0, te=6), acc=[CH]), 2, 10)
x("Respirer en levant les bras", "Atmen mit Armheben", "Inspirez en levant les bras, soufflez en les baissant.", "Atmen Sie beim Heben der Arme ein und beim Senken aus.",
  F(FDE, None, dict(hg=[150, 16], hd=[250, 16], v=4)), 2, 8)
x("Ouvrir un côté", "Eine Seite öffnen", "Un bras au-dessus de la tête, penchez-vous et respirez dans le côté.", "Ein Arm über den Kopf: neigen Sie sich und atmen Sie in die Seite.",
  F(FAS, dict(hg=[172, 56]), dict(ti=18, hg=[238, 60], cg=[196, 78], hd=[242, 206]), acc=[CF]), 2, 5, "u t10")
x("Souffler longtemps", "Lange ausatmen", "Inspirez sur 3 temps, soufflez sur 6 temps, épaules relâchées.", "Atmen Sie 3 Takte ein und 6 Takte aus, die Schultern sind locker.",
  F(FAS, dict(ep=5, v=8), dict(ep=-2, v=0), acc=[CF]), 2, 8)
x("Inspirer par paliers", "Stufenweise einatmen", "Inspirez en trois petites fois, puis soufflez en une seule.", "Atmen Sie in drei kleinen Stufen ein und in einem Zug aus.",
  C(ASS, dict(m=[178, 158], ca=[146, 172], v=0), dict(s=[151, 125], m=[184, 154], ca=[144, 168], v=9, te=-5), acc=[CH]), 2, 8)
x("Contracter et relâcher", "Anspannen und loslassen", "Allongé, serrez les poings 5 secondes, puis relâchez tout le corps.", "Ballen Sie im Liegen 5 Sekunden die Fäuste und lassen Sie dann den ganzen Körper los.",
  C(LON, dict(m=[170, 280]), dict(m=[150, 250], ca=[126, 280], ep=0, pa=-110, pb=-110)), 1, 8, "t5")
x("Souffler fort bouche ouverte", "Kräftig mit offenem Mund ausatmen", "Inspirez calmement, puis soufflez fort bouche ouverte, comme sur une vitre.", "Atmen Sie ruhig ein und dann kräftig mit offenem Mund aus, wie gegen eine Scheibe.",
  C(ASS, dict(v=9, m=[180, 178], ca=[148, 176]), dict(s=[174, 138], v=-2, m=[192, 184], ca=[156, 180], te=8), acc=[CH]), 2, 5)

ATTENDU = {"Cou": 12, "Épaule": 22, "Coude et main": 18, "Dos": 24, "Hanche": 20, "Genou": 18, "Cheville et pied": 14, "Équilibre": 12, "Respiration": 10}

VERSIONS = {
    "": ("Normale", "Normal"), "droite": ("Côté droit", "Rechte Seite"), "gauche": ("Côté gauche", "Linke Seite"),
    "facile": ("Petite amplitude", "Kleine Bewegung"), "lent": ("Très lentement", "Sehr langsam"),
    "tenu": ("Tenir 5 secondes", "5 Sekunden halten"), "elastique": ("Avec élastique", "Mit Band"), "charge": ("Avec charge légère", "Mit leichtem Gewicht"),
}


def versions_possibles(un_cote, tenu, elastique, charge):
    v = [""] + (["droite", "gauche"] if un_cote else []) + ["facile"]
    v += [] if tenu else ["lent", "tenu"]
    return v + (["elastique"] if elastique else []) + (["charge"] if charge else [])
