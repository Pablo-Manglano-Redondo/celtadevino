import html, json, sys
from datetime import date
from pathlib import Path
SITE = sys.argv[1] if len(sys.argv) > 1 else "https://celtadevino.pages.dev"
ROOT = Path(__file__).resolve().parent.parent
PUB = str(ROOT / "public")
L = json.loads((ROOT / "data" / "liga.json").read_text(encoding="utf-8"))
e = html.escape

NAMES = {"TALENTO DE BARRIO FC": "Talento de Barrio FC", "SIENAGA": "Siénaga", "PIAR FC": "Piar FC",
         "LEGION LATINA F.C.": "Legión Latina F.C.", "CELTA DE VINO": "Celta de Vino",
         "NOTTINGHAM MIEDO FC": "Nottingham Miedo FC", "VILLANUEVA DE ALCORON": "Villanueva de Alcorón",
         "F.FUTBOL": "Folla Fútbol", "LOS AVISPILLAS DE LA ALCARRIA": "Los Avispillas de la Alcarria",
         "LA PONFENTANILA": "La Ponfentanila"}
nm = lambda k: NAMES.get(k, k.title())

def dims(name):
    """Ancho y alto de un WebP leyendo su cabecera (sin dependencias)."""
    b = (Path(PUB) / "img" / f"{name}.webp").read_bytes()[:32]
    assert b[:4] == b"RIFF" and b[8:12] == b"WEBP", name
    t = b[12:16]
    if t == b"VP8 ":
        w, h = int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    elif t == b"VP8L":
        bits = int.from_bytes(b[21:25], "little"); w, h = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    elif t == b"VP8X":
        w, h = int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    else:
        raise ValueError(f"WebP no reconocido: {name}")
    return [str(w), str(h)]

def im(name, alt, cap=None, lazy=True, zoom=True):
    w, h = dims(name)
    cls = ' class="zoomable"' if zoom else ""
    ld = ' loading="lazy"' if lazy else ""
    fc = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure><img src="/img/{name}.webp" width="{w}" height="{h}" alt="{e(alt)}"{ld} decoding="async"{cls}>{fc}</figure>'

# --- datos de los partidos (cronológico) ---
M = [
    dict(n=1, id="j1", date="2026-10-18", dl="18 de octubre", home="Celta de Vino", away="Folla Fútbol", gh=2, ga=4),
    dict(n=2, id="j2", date="2026-10-24", dl="24 de octubre · Salesianos", home="Celta de Vino", away="Talento de Barrio", gh=1, ga=1),
    dict(n=3, id="j3", date="2026-11-08", dl="8 de noviembre", home="Celta de Vino", away="Piar FC", gh=1, ga=2),
    dict(n=4, id="j4", date="2026-11-15", dl="15 de noviembre · Salesianos", home="Siénaga", away="Celta de Vino", gh=1, ga=2),
    dict(n=5, id="j5", date="2026-11-22", dl="22 de noviembre", home="Celta de Vino", away="La Ponfentanila", gh=7, ga=0),
    dict(n=6, id="j6", date="2026-11-29", dl="29 de noviembre · Salesianos", home="Villanueva de Alcorón", away="Celta de Vino", gh=4, ga=4),
    dict(n=7, id="j7", date="2026-12-13", dl="13 de diciembre", home="Celta de Vino", away="Nottingham Miedo", gh=9, ga=2),
    dict(n=8, id="j8", date="2026-12-19", dl="19 de diciembre", home="Los Avispillas de la Alcarria", away="Celta de Vino", gh=0, ga=2),
]
for m in M:
    cf, ca = (m["gh"], m["ga"]) if m["home"] == "Celta de Vino" else (m["ga"], m["gh"])
    m["cf"], m["ca"] = cf, ca
    m["rival"] = m["away"] if m["home"] == "Celta de Vino" else m["home"]
    m["res"] = "win" if cf > ca else "draw" if cf == ca else "loss"
    m["resl"] = {"win": "Victoria", "draw": "Empate", "loss": "Derrota"}[m["res"]]
LM = {m["jornada"]: m for m in L["matches"] if "CELTA DE VINO" in (m["home"], m["away"])}
for m in M:
    lm = LM[m["n"]]
    mine_home = lm["home"] == "CELTA DE VINO"
    if lm["hg"] is None:  # la liga todavía no ha subido el resultado: se usa el de la crónica hasta el próximo sync
        print(f'AVISO: la liga aún no publica la jornada {m["n"]}; se usa el resultado de la crónica ({m["cf"]}-{m["ca"]}). '
              'La clasificación y los goleadores irán por detrás hasta que se actualice.', file=sys.stderr)
        lm["hg"], lm["ag"] = (m["cf"], m["ca"]) if mine_home else (m["ca"], m["cf"])
    lcf, lca = (lm["hg"], lm["ag"]) if mine_home else (lm["ag"], lm["hg"])
    assert (lcf, lca) == (m["cf"], m["ca"]), (
        f'La crónica de la jornada {m["n"]} ({m["cf"]}-{m["ca"]}) no coincide con la liga ({lcf}-{lca})')
    m["kit"] = "h" if mine_home else "a"
    m["lm"] = lm
by = {m["id"]: m for m in M}

KITS = {"h": "Equipación local: azul y blanco", "a": "Equipación visitante: negro y azul"}
def kit(k):
    return f'<span class="kit k{k}" role="img" aria-label="{KITS[k]}" title="{KITS[k]}"></span>'

def marc(m):
    return (f'<p class="marc w-{m["res"]} k{m["kit"]}"><span class="tag">{m["resl"]}</span>{kit(m["kit"])}'
            f'<span>{nm(m["lm"]["home"])} <b>{m["lm"]["hg"]} - {m["lm"]["ag"]}</b> {nm(m["lm"]["away"])}</span></p>')

def kick(m, extra=""):
    return f'<div class="kick">Jornada {m["n"]} · <time datetime="{m["date"]}">{m["dl"]}</time>{extra}</div>'

# --- crónicas ---
j7_foto = (im("j7-plantilla", "Foto de la plantilla del Celta de Vino con la camiseta celeste tras la goleada al Nottingham Miedo",
              "La plantilla posa bajo la portería tras la felpa al Nottingham Miedo: nueve goles, once sonrisas y cero rastro de resaca (mentira).", lazy=False)
           if (Path(PUB) / "img" / "j7-plantilla.webp").exists() else "")
j7 = f'''<article class="chron lead" id="j7" aria-labelledby="t7">
{kick(by["j7"])}
<h3 class="hl" id="t7">Felpa del Celta de Vino al Nottingham Miedo FC: 9-2</h3>
<p class="dek">Cuatro goles de Diego, dos de David, dos de Mario (el normal) y uno de Álvaro para abrir las puertas del manicomio.</p>
{marc(by["j7"])}
{j7_foto}
<div class="cols dc"><p>Al fin un partidito como para verlo. Ni mus ni pollas ni tingam miedo ni la hostia puta. Felpa al canto y 9-2 para firmar un finde de los que nos gustan, ganamos con una resaca como un piano de cola. 4 goles de Diego para pelear el pichichi de la liga, 2 de David, 2 de Mario (el normal) y un gol de Álvaro para abrir las puertas del manicomio. A la vuelta del descanso Pacheco decide que para que va a bajar si ya somos muchos y que hasta que no meta no se iba (se ha tenido que ir). Aitor no ha venido y hemos tenido al puma del Amazonas, dos golitos que le han enciscado y más regates que Ronaldinho prime.</p></div>
<h4 class="sub2">Goleadores</h4>
<dl class="gol"><div><dt><b>Diego</b></dt><dd>4 goles</dd></div><div><dt><b>David</b></dt><dd>2 goles</dd></div><div><dt><b>Mario</b></dt><dd>2 goles</dd></div><div><dt><b>Álvaro</b></dt><dd>1 gol</dd></div></dl></article>'''

j8_foto = (im("j8-plantilla", "Jugadores del Celta de Vino celebrando el 2-0 bajo la portería, con uno en volandas y otro haciendo el pino",
              "El Celta de Vino celebra el 2-0 bajo la portería del Diocesano (con uno en volandas y otro haciendo el pino) en una instantánea tirada en x0.5 por un jugador rival al que, lógicamente, tampoco le apetecía acercarse mucho.", lazy=False)
           if (Path(PUB) / "img" / "j8-plantilla.webp").exists() else "")
j8 = f'''<article class="chron lead" id="j8" aria-labelledby="t8">
{kick(by["j8"]).replace("Jornada 8 · ", "Jornada 8 · Crónica del ")}
<h3 class="hl" id="t8">El Celta de Vino se abriga con una victoria de oficio antes de Navidad ante Las Avispillas de la Alcarria (2-0)</h3>
<p class="dek">Pablo, desde el mediocampo y con un rebote, y Diego, con un disparo cruzado a bote pronto, deciden en la primera parte. Aitor salva el partido con un paradón nada más arrancar la segunda mitad bajo la mirada de una afición rival que se volvió a casa con las manos vacías y un buen catarro.</p>
{marc(by["j8"])}
{j8_foto}
<div class="cols dc"><p>Hay tardes de fútbol en las que se gana jugando bonito y otras en las que se gana sacando el mono de trabajo y las espinilleras de acero. El Celta de Vino firmó este sábado 19 de diciembre, en la jornada 8, una de las segundas. Bajo el frío y la lluvia del Diocesano, el equipo supo sobreponerse a las bajas y derrotar por 2-0 a Las Avispillas de la Alcarria para sumar tres puntos de oro antes del parón navideño; lo único que ganaron el rival y su numerosa afición —bastante más numerosa que la nuestra, porque hoy en nuestra banda solo estaban los lesionados— fue un buen resfriado con la tarde de perros que hacía.</p>
<p>No era una hora apetecible a las 17:15. El termómetro rondaba los cinco grados, empezó lloviznando y la banda celtista presentó una estampa inédita en lo que va de curso: ni un solo aficionado externo apoyando a los nuestros. Eso sí, el honor de la grada lo salvaron Iván y Adri, que a pesar de estar lesionados se chuparon el frío y el agua desde fuera para arropar al equipo y no dejarlos solos. A ellos se sumaron en la lista de ausencias Ezequiel, Johan y Alvarito.</p>
<p>Por suerte, la lluvia que incomodó en el Diocesano también suspendió el partido del Tórtola, lo que permitió que el equipo pudiera contar con Pacheco para llegar a ocho jugadores disponibles. Sin los capitanes habituales, Pacheco asumió el brazalete y llevó las riendas del partido con autoridad: poco gol en las botas, pero una rigidez y un oficio en defensa fundamentales para cerrar la portería con candado.</p>
<p>Con todo en contra, el Celta de Vino salió serio, compacto y decidido a resolver por la vía rápida. El primer golpe llegó en la primera parte de la manera más propia del fútbol de barro: Pablo armó la pierna desde el mediocampo y su disparo, tras tocar en un rebote de esos que ni en los resúmenes de segunda regional se explican, sorprendió al portero rival para abrir la lata (1-0). Un gol histórico donde los haya: aunque la liga ya le había adjudicado dos tantos que en realidad no había metido él, este sí es su primer gol «legal» y el primero que sube de verdad a las estadísticas del equipo como goleador. Por fin nadie le puede impugnar el acta.</p>
<p>Lejos de conformarse, el equipo mantuvo la intensidad y encontró el segundo antes del descanso. Esta vez fue Diego quien, con un gran disparo cruzado a bote pronto, amplió la ventaja y dejó el partido muy encarrilado (2-0). Un dato para enmarcar: sin ser delantero sino hombre de banda, con este tanto el extremo se coloca pichichi de la categoría con nueve goles. Eso sí, no salió ileso de la batalla: además del gol, se llevó un buen pisotón «amistoso» de Mario el normal (que no de Pacheco, que bastante tiene el capitán con lo suyo), en la que fue la guinda de un partido espantoso y para no verlo del propio Mario. Menos mal que el cuerpo médico del equipo estaba prevenido: tocó tirar de ese mítico bote de Reflex que había comprado Aitor —el auténtico pilar silencioso de este vestuario, que arregla lo mismo un esguince que un matrimonio— para que Diego pudiera seguir en pie. Aun así, el extremo ya tiene claro el tratamiento definitivo para esta noche: hielo… concretamente el de las copas que se va a tomar en Ciruelas.</p>
<p>La segunda mitad exigió otro tipo de fútbol: el de saber sufrir, despejar balones a la estratosfera y defender el resultado. Las Avispillas salieron dispuestas a recortar distancias desde el primer minuto y tuvieron la más clara nada más reanudarse el juego. Sin embargo, ahí emergió la figura de Aitor, que firmó un paradón decisivo en un mano a mano para evitar el 2-1 y dejarle al delantero rival la cara de quien se ha olvidado las llaves dentro de casa.</p>
<p>A partir de esa intervención, el Celta de Vino se cerró bien atrás, administró los tiempos y apenas concedió opciones al rival. Con un trabajo coral impecable de los ocho guerreros disponibles y una actuación arbitral notable —seguramente el mejor colegiado de lo que va de temporada tras las siete jornadas anteriores, en las que alguno parecía que pitaba de memoria—, el marcador ya no se movió. Eso sí, mención honorífica obligada fuera del césped para Markelius, el segurata del hospital y hombre amado por todo Tórtola de Henares, que se convirtió en el auténtico héroe en la sombra de la tarde al recuperar dos balones que el equipo había colado en el recinto con más fuerza que puntería.</p>
<p>Al final, pitido final y sensación de deber cumplido. Ganar en un día gris, con frío, lluvia, en cuadro y con los dos lesionados tirando del carro desde la banda demuestra que este equipo también sabe competir cuando toca ponerse el mono de faena. Con estos tres puntos en el bolsillo, el Celta de Vino despide el año futbolístico y se marcha de parón navideño escalando posiciones hasta situarse, por el momento y a la espera de otros resultados, terceros con 14 puntos. ¡Felices fiestas, cuidado con los turrones y con el exceso de alcohol, y a recargar pilas para la vuelta!</p></div>
<h4 class="sub2">Goleadores</h4>
<dl class="gol"><div><dt><b>Pablo</b></dt><dd>1 gol</dd></div><div><dt><b>Diego</b></dt><dd>1 gol</dd></div></dl></article>'''

j6_foto = (im("j6-plantilla", "Foto de la plantilla del Celta de Vino tras el partido contra el Villanueva de Alcorón",
              "Los chavales posando tras el pitido final bajo los focos de Salesianos, con siete grados y cara de haber visto un fantasma.", lazy=False)
           if (Path(PUB) / "img" / "j6-plantilla.webp").exists() else "")
j6 = f'''<article class="chron lead" id="j6" aria-labelledby="t6">
{kick(by["j6"])}
<h3 class="hl" id="t6">El Celta de Vino remonta con épica y deja escapar la victoria ante el Villanueva de Alcorón (4-4)</h3>
<p class="dek">Adrián (2), Diego y Johan hacen los deberes, Ezequiel le regala un penalti al portero rival y el arquero del Villanueva se viste de Roberto Carlos en el descuento para dejarnos con cara de tontos.</p>
{marc(by["j6"])}
{j6_foto}
<div class="cols dc"><p>Hay partidos que se pierden porque el rival es bueno y otros en los que directamente te haces el harakiri tú solo. Lo del Celta de Vino ante el Villanueva de Alcorón fue una clase magistral de fútbol 7 al revés. Jugando en superioridad numérica desde antes del descanso y remontando hasta el 3-4, el equipo decidió tirar los tres puntos por la borda y se marchó con un 4-4 que duele más que un balonazo en la oreja con frío.</p>
<p>El domingo 29 de noviembre no era un domingo cualquiera: día de elecciones, siete grados bajo los focos y partido a las 19:15. En la grada había menos gente que en un concierto de música clásica; entre las urnas y el frío, aquello parecía un entrenamiento a puerta cerrada. Encima el equipo llegó en cuadro: uno pringando en una mesa electoral y dos en la enfermería, incluido el capitán habitual, Iván. El brazalete lo heredó Adrián, que se dejó literalmente el físico en el césped y acabó lesionado en el partido por tirar del carro.</p>
<p>El duelo empezó como siempre: «Cuidado que tienen buena salida de balón», y al minuto diez ya íbamos 2-0 abajo. Adrián recortó distancias para maquillar el asunto, pero el Villanueva volvió a mojar para poner el 3-1. Con el partido más cuesta arriba que la cuesta de enero, el Celta empezó a tirar desde su casa topándose con un portero rival que hoy se había tomado tres cafés. Para colmo, con 3-1, Ezequiel agarró el balón desde los siete metros y dijo: «Mételo tú, que a mí me da la risa». Penalti directo a las manos del portero.</p>
<p>El giro de guion llegó a dos minutos del descanso: un jugador del Villanueva se calentó la boca faltando al respeto y se fue a la ducha antes de tiempo. Un hombre más para el Celta. Todo de cara. Qué podía salir mal.</p>
<p>En la segunda mitad, el Villanueva metió el autobús y el Celta empezó a tocarla como el Barça de Guardiola pero en versión hacendado. Al final, tanto va el cántaro a la fuente que el muro cayó: Diego puso el 3-2, Johan empató a tres y Adrián, cojo y todo, clavó el 3-4. Remontada épica. A celebrarlo al córner como si hubiéramos ganado el Mundial.</p>
<p>«Fue un partido muy difícil que se nos ponía en contra (un 3-0 que en realidad era 3-1, pero el capitán tiene memoria selectiva), pero gracias a la roja al rival pudimos atacar con mayor intensidad y darle la vuelta al marcador», explica Adrián, que si llega a ir perdiendo de cuatro te dice que remontaron un 7-0.</p>
<p>Y cuando ya estábamos haciendo cuentas para celebrar la victoria, llegó el momento cumbre del antifútbol. Últimos minutos, falta a favor del Villanueva en su propio campo. Se acerca su portero —el mismo que lo había parado todo—, le pega un zapatazo al cielo de Salesianos y el balón, teledirigido, se cuela hasta la cocina. 4-4. Ni tiempo de reaccionar tuvo el pobre Aitor bajo palos, que se quedó mirando el balón con cara de: «Páralo tú, que a mí me da la risa».</p>
<p>«Fue una acción desafortunada: recibimos un gol inesperado y nuestro portero no tuvo tiempo de reaccionar», lamenta el capitán, intentando explicar lo inexplicable.</p>
<p>Adrián se llevó el MVP con su doblete (y su baile de cifras), acompañado por Diego y Johan en el ataque. Arriba somos una apisonadora, pero atrás montamos una verbena digna de las fiestas de nuestro pueblo este fin de semana: cuatro goles en contra, el último de portería a portería y jugando contra seis. Moraleja del domingo: ni con uno más, ni remontando, ni en día de elecciones se libra uno de hacer el ridículo en el descuento.</p></div>
<h4 class="sub2">Goleadores</h4>
<dl class="gol"><div><dt><b>Adrián</b></dt><dd>2 goles · MVP</dd></div><div><dt><b>Diego</b></dt><dd>1 gol</dd></div><div><dt><b>Johan</b></dt><dd>1 gol</dd></div></dl></article>'''

j5 = f'''<article class="chron lead" id="j5" aria-labelledby="t5">
{kick(by["j5"]).replace("Jornada 5 · ", "Jornada 5 · Crónica del ")}
<h3 class="hl" id="t5">Goleada histórica: el Celta de Vino arrolla a La Ponfentanila por 7-0</h3>
<p class="dek">Portería a cero, siete goles repartidos entre cinco goleadores y soles eclipsaos.</p>
{marc(by["j5"])}
{im("j5-plantilla", "Foto de la plantilla del Celta de Vino al completo, con dos jugadores boca abajo", "La plantilla al completo, con dos miembros que prefirieron ver el partido desde otra perspectiva.", lazy=False)}
<div class="cols dc"><p>Contundente victoria de nuestro equipo dejando la portería a cero, con una gran defensa y una gran actuación de cara a portería. Buen partido, buenos goles y, sobre todo, muy buen fútbol. ¡A por los siguientes!</p></div>
<h4 class="sub2">La crónica del vestuario</h4>
<div class="cols"><p>Tomo las riendas de este perfil. Partidito como para no verlo, 7 goles como 7 soles, pero soles eclipsaos. Abre el marcador Iván con un gol que es para que pida el cambio y se vaya a echar la lotería (viendo las que ha fallado, la semana que viene sale Nicolás de titular).</p>
<p>El segundo gol no se lo van a dar a Pablo, pero es para que se lo den al portero y Diego siga sin goles en la web. Mario Pacheco, ni de delantero ni de medio: hoy no le metía gol al arcoíris ni aunque le dejaran. Completan la lista de goleadores Adrián y Mario.</p>
<p>Aitor afirma haber venido, pero vete tú a saber. La semana que viene, más, pero no mejor, porque es imposible e inviable. Este peluche se va a su estuche.</p></div>
<h4 class="sub2">Goleadores</h4>
<dl class="gol"><div><dt><b>Diego</b></dt><dd>2 goles</dd></div><div><dt><b>Mario</b></dt><dd>2 goles</dd></div><div><dt><b>Adrián</b></dt><dd>1 gol</dd></div><div><dt><b>Nicoforlán</b></dt><dd>1 gol</dd></div><div><dt><b>Iván</b></dt><dd>el gol de su vida</dd></div></dl>
<div class="mos">{"".join([
 im("j5-01", "Jugadores del Celta de Vino en marcha hacia el centro del campo tras un gol", "Marcha triunfal hacia el centro del campo, con gol incluido."),
 im("j5-02", "Jugadores del Celta de Vino abrazados celebrando un gol", "Abrazo de gol, o eso parece. Hubo siete ocasiones para repetirlo."),
 im("j5-03", "Adrián (12) disputando el balón con un rival", "Adrián (12) acabaría anotando. Su rival, no."),
 im("j5-04", "Jugador del Celta de Vino con aire tranquilo durante el partido", "Portería a cero y la calma de quien ha venido de paseo."),
 im("j5-05", "Pacheco (8) avanzando hacia la portería", "Pacheco (8) rumbo a portería. Según el vestuario, el arcoíris no corría peligro."),
 im("j5-06", "Jugador con brazalete verde y las manos en la cadera", "Brazalete verde, manos en la cadera y cara de pedir el octavo."),
 im("j5-07", "Jugador del Celta de Vino durante un disparo lejano", "Disparo lejano. No consta si fue gol, pero todo suma en un 7-0."),
 im("j5-08", "Duelo individual con un rival de camiseta negra y dorada", "Duelo individual con un rival de negro y dorado. Marcador final: 7-0."),
 im("j5-09", "Jugador del Celta de Vino pensativo", "El futbolista pensativo: ¿cómo explicar siete goles sin parecer arrogante?"),
 im("j5-10", "Jugador del Celta de Vino en el campo", "La semana que viene, más; pero no mejor."),
])}</div>
<p class="conv">Fotografías: @fotografias_likesarts.</p></article>'''

j4 = f'''<article class="chron lead" id="j4" aria-labelledby="t4">
{kick(by["j4"])}
<h3 class="hl" id="t4">¡Partidazo del Celta de Vino! Primera victoria: Siénaga 1 - 2 Celta de Vino</h3>
<p class="dek">Diego abrió el marcador, Mario anotó el segundo y Aitor se echó el partido a la espalda.</p>
{marc(by["j4"])}
{im("j4-plantilla", "Foto de la plantilla del Celta de Vino posando con una bandera", "La plantilla posa con la bandera. Por fin, una foto con motivos para sonreír.")}
<div class="cols dc"><p>¡Partidazo del equipo! Diego abrió el marcador y Mario anotó el segundo. En el último segundo encajamos un gol, pero nada empaña el gran encuentro realizado.</p>
<p>Mención especial para nuestro portero Aitor, que ha hecho un auténtico partidazo, sacando de quicio a los rivales con sus intervenciones y llevándose incluso la enhorabuena del árbitro. ¡Y qué decir de nuestros defensas, que han estado espectaculares!</p>
<p>Gracias también a toda la afición que ha venido a animarnos. Hemos sentido vuestro cariño y apoyo durante todo el partido.</p>
<p>Tras tres jornadas sin ganar, llegó la primera alegría del año. Fotografías: @fotografias_likesarts.</p></div>
<div class="mos">{"".join([
 im("j4-01", "Adrián (12) protegiendo el balón", "Adrián (12) protege el balón. El balón no había pedido ayuda."),
 im("j4-02", "Aitor, el portero, recibiendo la enhorabuena del árbitro", "Aitor, visto por última vez recibiendo la enhorabuena del árbitro."),
 im("j4-03", "Ivani (10), con el brazalete de capitán", "Ivani (10), con el brazalete bien visible por si alguien dudaba."),
 im("j4-04", "Kimbo (3) de espaldas durante una jugada", "Kimbo (3), en su posición favorita: de espaldas al peligro."),
 im("j4-05", "Duelo por el balón en la frontal del área", "Duelo en la frontal. El balón, mientras tanto, de vacaciones."),
 im("j4-06", "Jugador del Celta de Vino corriendo por la banda", "Carrera por la banda. Destino: desconocido."),
])}</div></article>'''

j3 = f'''<article class="chron" id="j3" aria-labelledby="t3">
{kick(by["j3"])}
<h3 class="hl" id="t3">Piar FC se lleva un duelo de puntería: 1-2</h3>
{marc(by["j3"])}
{im("j3-plantilla", "Foto de equipo del Celta de Vino tras el partido", "Los ciegos, afortunados, no pudieron ver esta foto de equipo.")}
<div class="cols dc"><p>Bueno, no hay un resumen muy currado esta vez: jugando como nunca, perdiendo como siempre. Qué suerte tienen los ciegos de no vernos.</p><p>Tiramos mucho a puerta, pero nuestros jugadores no la meten ni dentro ni fuera del campo. Derrota, 1-2.</p></div></article>'''

j2 = f'''<article class="chron" id="j2" aria-labelledby="t2">
{kick(by["j2"])}
<h3 class="hl" id="t2">Empate que sabe a poco ante Talento de Barrio</h3>
{marc(by["j2"])}
{im("j2-plantilla", "Foto de equipo del Celta de Vino tras el empate", "Tras el empate: caras de haber merecido más.")}
<div class="cols dc"><p>Nos vamos con un empate que nos sabe a poco, cualquiera de los dos equipos se podía haber llevado los 3 puntos. 0-1 hasta mediados de la segunda parte, donde un penalti clarísimo nos favoreció para poder marcar el empate (Iván) y luchar hasta el final.</p><p>Buenas sensaciones y a por el siguiente partido.</p></div>
<figure class="vid"><video controls playsinline preload="none" width="360" height="640" poster="/img/j2-gol-poster.webp" src="/img/j2-gol.mp4"></video><figcaption>Gol importantísimo de nuestro capitán Ivani: el penalti del empate.</figcaption></figure>
<p class="conv"><b>Convocados (17:15 h):</b> Mario, Pablo, Nicolás, Iván, Diego, David, Johan, Aitor, Zequi, Álvaro y Adrián.</p></article>'''

j1 = f'''<article class="chron" id="j1" aria-labelledby="t1">
{kick(by["j1"])}
<h3 class="hl" id="t1">Debut con derrota ante Folla Fútbol</h3>
{marc(by["j1"])}
{im("j1-plantilla", "Foto de la plantilla fundacional del Celta de Vino", "Plantilla fundacional, posando sin sospechar el gol en propia puerta que le esperaba.")}
<div class="cols dc"><p>Primer partido con un resultado desfavorable, 4-2 y a casa. Un partido tenso hasta los minutos finales en los cuales una jugada desafortunada ha provocado un gol en propia puerta que nos ponía con un 2-3 en contra, y un penalti muy claro en contra en el cual los rivales aprovechaban la oportunidad para finiquitar el resultado.</p><p><b>Conclusión: bebiendo como nunca, perdiendo como siempre.</b></p></div></article>'''


# --- datos de la liga (data/liga.json, generado por tools/sync_liga.py) ---
ME = "CELTA DE VINO"
FIELDS = {"HO1": "Horche 1", "HO2": "Horche 2", "DIO": "Diocesano", "DI2": "Diocesano 2", "SA1": "Salesianos 1", "SA2": "Salesianos 2"}
DOW = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MONTHS = ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MONTHS_L = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DOW_L = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
FETCHED = date.fromisoformat(L["fetched"])
FETCHED_ES = f'{FETCHED.day} de {MONTHS_L[FETCHED.month]} de {FETCHED.year}'
SRC = L["source"]

ST = L["standings"]
me = next(r for r in ST if r["team"] == ME)
G, E, P, GF, GC = me["pg"], me["pe"], me["pp"], me["gf"], me["gc"]
played = {}
for m in L["matches"]:
    played.setdefault(m["jornada"], []).append(m["hg"] is not None)
done = max([j for j, v in played.items() if all(v)] or [0])

def th(label, full, cls=""):
    return f'<th scope="col" class="{cls}" title="{full}">{label}</th>' if cls else f'<th scope="col" title="{full}">{label}</th>'

rows = []
for r in ST:
    c = ' class="me"' if r["team"] == ME else ""
    dg = f'{r["dg"]:+d}' if r["dg"] else "0"
    rows.append(f'<tr{c}><td class="n">{r["pos"]}</td><th scope="row">{nm(r["team"])}</th><td>{r["pj"]}</td><td class="hm">{r["pg"]}</td><td class="hm">{r["pe"]}</td><td class="hm">{r["pp"]}</td>'
                f'<td class="hm">{r["gf"]}</td><td class="hm">{r["gc"]}</td><td>{dg}</td><td class="pt">{r["pts"]}</td></tr>')
tabla = (f'<div class="tw"><table class="tabla"><caption>4ª División Guadalajara · tras la jornada {done}</caption><thead><tr>'
         + th("#", "Posición", "n") + '<th scope="col">Equipo</th>' + th("PJ", "Partidos jugados") + th("G", "Ganados", "hm") + th("E", "Empatados", "hm")
         + th("P", "Perdidos", "hm") + th("GF", "Goles a favor", "hm") + th("GC", "Goles en contra", "hm") + th("DG", "Diferencia de goles")
         + th("Pts", "Puntos") + '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')

def fdate(iso):
    d = date.fromisoformat(iso)
    return d, f'{DOW[d.weekday()]} {d.day} {MONTHS[d.month]}'

nxt = next((m for m in L["matches"] if ME in (m["home"], m["away"]) and m["hg"] is None), None)
cal = []
for j in sorted(played):
    ms = [m for m in L["matches"] if m["jornada"] == j]
    d0, d1 = min(m["date"] for m in ms), max(m["date"] for m in ms)
    a, b = date.fromisoformat(d0), date.fromisoformat(d1)
    rango = f'{a.day} {MONTHS[a.month]}' if a == b else (f'{a.day}–{b.day} {MONTHS[b.month]}' if a.month == b.month else f'{a.day} {MONTHS[a.month]} – {b.day} {MONTHS[b.month]}')
    items = []
    for m in sorted(ms, key=lambda m: (m["date"], m["time"] or "99")):
        mine = ME in (m["home"], m["away"])
        d, ds = fdate(m["date"])
        cls = ["m"]
        res = ""
        if mine:
            cls.append("me")
            if m["hg"] is not None:
                cf, ca = (m["hg"], m["ag"]) if m["home"] == ME else (m["ag"], m["hg"])
                cls.append("w-" + ("win" if cf > ca else "draw" if cf == ca else "loss"))
            elif m is nxt:
                cls.append("next")
        score = f'<b>{m["hg"]} - {m["ag"]}</b>' if m["hg"] is not None else '<b class="pend">vs</b>'
        when = f'<time datetime="{m["date"]}">{ds}</time>' + (f' · {m["time"]}' if m["time"] else "")
        campo = FIELDS.get(m["field"], m["field"]) or ("campo por confirmar" if m["time"] else "")
        fld = f'<span class="fld">{campo}</span>' if campo else '<span class="fld"></span>' 
        tag = '<span class="nx">Próximo</span>' if m is nxt else ""
        ks = kit("h" if m["home"] == ME else "a") + " " if mine else ""
        items.append(f'<li class="{" ".join(cls)}"><span class="when">{ks}{when}</span>'
                     f'<span class="tm h">{nm(m["home"])}</span>{score}<span class="tm a">{nm(m["away"])}</span>{fld}{tag}</li>')
    cal.append(f'<section class="jor" aria-labelledby="cj{j}"><h3 id="cj{j}">Jornada {j} <small>{rango}{"" if any(m["time"] for m in ms) else " · horarios por confirmar"}</small></h3><ol class="mt">{"".join(items)}</ol></section>')

if nxt:
    d, ds = fdate(nxt["date"])
    casa = nxt["home"] == ME
    proximo = (f'<p class="proximo"><span class="kick">Próximo partido · Jornada {nxt["jornada"]}</span><br>'
               f'<b>{nm(nxt["home"])} - {nm(nxt["away"])}</b><br>'
               f'{DOW_L[d.weekday()]} {d.day} de {MONTHS_L[d.month]}'
               + (f' · {nxt["time"]} h' if nxt["time"] else '') + ' · '
               + (FIELDS.get(nxt["field"], nxt["field"]) or "campo por confirmar") + f' · {"en casa" if casa else "fuera"}</p>')
else:
    proximo = ""

sc = L["scorers"]
TOTAL_G = sum(s["goals"] for s in sc)
def srow(s, cls=""):
    c = f' class="{cls}"' if cls else ""
    avg = f'{s["goals"] / s["pj"]:.2f}'.replace(".", ",") if s["pj"] else "–"
    return (f'<tr{c}><td class="n">{s["rank"]}</td><th scope="row">{s["name"]}<span class="eq">{nm(s["team"])}</span></th><td class="team">{nm(s["team"])}</td>'
            f'<td class="hm">{s["pj"]}</td><td class="hm">{avg}</td><td class="pt">{s["goals"]}</td></tr>')
def stable(rows_html, caption, key):
    return (f'<div class="tw"><table class="tabla gt" data-goles="{key}"><caption>' + caption + '</caption><thead><tr>' + th("#", "Posición en el ranking", "n")
            + '<th scope="col">Jugador</th><th scope="col" class="team">Equipo</th>' + th("PJ", "Partidos jugados", "hm") + th("Media", "Goles por partido jugado", "hm")
            + th("Goles", "Goles") + '</tr></thead><tbody>' + rows_html + '</tbody></table></div>')
TOP_N = 10
top = stable("".join(srow(s, "me" if s["team"] == ME else "") for s in sc[:TOP_N]),
             f'Máximos goleadores de la liga · <span data-total="jugadores">{len(sc)}</span> jugadores han marcado (<span data-total="liga">{TOTAL_G}</span> goles)', "top")
mine = [s for s in sc if s["team"] == ME]
mine_tbl = stable("".join(srow(s) for s in mine), f'Goleadores del Celta de Vino · <span data-total="celta">{sum(s["goals"] for s in mine)}</span> goles', "celta")
if sum(s["goals"] for s in mine) != GF:
    print(f"AVISO: los goleadores del Celta suman {sum(s['goals'] for s in mine)} y el equipo lleva {GF} goles", file=sys.stderr)

# Broma (solo en el navegador, la hace public/goleadores.js): pulsar a Diego o a Mario le suma un gol
# solo a ese jugador y se lo quita a Pablo (nunca por debajo de 0); cada nombre una sola vez por visita.
# No toca data/liga.json.
BROMA = {"suman": ["Diego Romero Lopez", "Mario Manglano Redondo"], "resta": "Pablo Manglano Redondo"}
celta_names = [s["name"] for s in mine]
if all(celta_names.count(n) == 1 for n in BROMA["suman"] + [BROMA["resta"]]):
    gdata = {"top": TOP_N, "broma": BROMA,
             "players": [{"name": s["name"], "team": nm(s["team"]), "me": s["team"] == ME, "pj": s["pj"], "goals": s["goals"], "rank": s["rank"]} for s in sc]}
    GOLES_DATA = ('<script type="application/json" id="goles-data">'
                  + json.dumps(gdata, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>")
else:
    print("AVISO: no encuentro a Diego, Mario y Pablo (una sola vez cada uno) en los goleadores del Celta; la broma de los goles queda desactivada", file=sys.stderr)
    GOLES_DATA = ""

def srcnote(extra=""):
    return f'<p class="src">Datos de la <a href="{SRC}" target="_blank" rel="noopener">web oficial de la liga</a> · actualizado el {FETCHED_ES}.{extra}</p>'

SEC_LIGA = f"""
<section class="sec" id="clasificacion" aria-labelledby="h-clas"><h2 id="h-clas">Clasificación</h2>
{tabla}
{srcnote()}
</section>

<section class="sec" id="calendario" aria-labelledby="h-cal"><h2 id="h-cal">Calendario</h2>
<div class="vista" id="vista" hidden><button type="button" data-v="celta" aria-pressed="true">Solo el Celta</button><button type="button" data-v="all" aria-pressed="false">Toda la liga</button></div>
<div class="cal" id="cal" data-view="all">
{"".join(cal)}
</div>
{srcnote(" Las horas y los campos pueden cambiar: consulta siempre la web de la liga.")}
</section>

<section class="sec" id="goleadores" aria-labelledby="h-gol"><h2 id="h-gol">Goleadores</h2>
{top}
{mine_tbl}
{GOLES_DATA}
{srcnote()}
</section>
"""


# --- himno ---
HIMNO = ROOT / "data" / "himno-letra.txt"
letra = ""
if HIMNO.exists():
    stanzas = [t.strip() for t in HIMNO.read_text(encoding="utf-8").split("\n\n") if t.strip()]
    letra = ('<details class="letra"><summary>Ver la letra</summary><div class="estrofas">'
             + "".join("<p>" + "<br>".join(html.escape(l) for l in st.splitlines()) + "</p>" for st in stanzas)
             + '</div></details>')
w, h = dims("himno-portada")
SEC_HIMNO = f"""
<section class="sec" id="himno" aria-labelledby="h-himno"><h2 id="h-himno">El himno</h2>
<div class="himno">
<figure class="disco"><img src="/img/himno-portada.webp" width="{w}" height="{h}" alt="Portada del himno «Domingos en el barro»: una bota de fútbol entre salpicaduras de vino tinto" loading="lazy" decoding="async"></figure>
<div class="himno-txt">
<div class="kick">Himno oficial · 2:43 · 17 de noviembre</div>
<h3 class="hl">Domingos en el barro</h3>
<p>El himno oficial del Celta de Vino. Dale al play, sube el volumen y brinda.</p>
<audio controls preload="none" src="/img/himno.m4a">Tu navegador no puede reproducir audio. <a href="/img/himno.m4a">Descarga el himno</a>.</audio>
{letra}
</div></div>
</section>
"""

# --- forma / cifras ---
CH = {m["n"] for m in M}  # jornadas con crónica
form = ""
for j in sorted(LM):
    lm = LM[j]
    if lm["hg"] is None:
        continue
    mine_home = lm["home"] == ME
    cf, ca = (lm["hg"], lm["ag"]) if mine_home else (lm["ag"], lm["hg"])
    res = "win" if cf > ca else "draw" if cf == ca else "loss"
    rival = nm(lm["away"] if mine_home else lm["home"])
    form += (f'<li><a class="w-{res}" href="#{"j%d" % j if j in CH else "calendario"}"><em>{ {"win": "Victoria", "draw": "Empate", "loss": "Derrota"}[res] }</em>'
             f'<b>{cf} - {ca}</b>J{j} · {rival}</a></li>')
stats = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in
                [("Puesto", f'{me["pos"]}º'), ("Puntos", me["pts"]), ("Jugados", me["pj"]), ("Ganados", G), ("Empates", E), ("Perdidos", P), ("Goles a favor", GF), ("Goles en contra", GC)])

TITLE = "El Celta de Vino · Diario de un equipo de fútbol 7"
DESC = "Diario oficial del Celta de Vino, equipo de fútbol 7 en la Liga A+7: crónicas, clasificación, calendario, goleadores y fotos de cada jornada de la temporada 2026."
ld = {
    "@context": "https://schema.org", "@type": "SportsTeam", "name": "Celta de Vino", "sport": "Fútbol 7",
    "foundingDate": "2026", "logo": f"{SITE}/icon-512.png", "url": f"{SITE}/",
    "sameAs": ["https://www.instagram.com/celtadevino.2026"],
    "memberOf": {"@type": "SportsOrganization", "name": "Liga A+7"},
}

page = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f4efe4" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1b1715" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{SITE}/">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Celta de Vino">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="El Celta de Vino">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Escudo del Celta de Vino: cruz de Santiago burdeos con corona y copa de vino">
<meta name="twitter:card" content="summary_large_image">
<script src="/theme.js"></script>
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
<div class="w">
<header>
<div class="top"><span id="fecha">Edición digital</span><span>Temporada 2026 · Nº 1</span><span>Liga A+7</span><button class="tt" id="tema" type="button" hidden>☾ Oscuro</button></div>
<h1><a href="#top" id="top">El Celta de Vino</a></h1>
<p class="sub">Diario oficial de un equipo recién nacido, con mucha sed de gloria</p>
<div class="band" aria-hidden="true"></div>
<hr class="rule">
<nav class="nav" aria-label="Secciones">
<a href="#presentacion">Presentación</a><a href="#ficha">Ficha</a><a href="#himno">Himno</a><a href="#temporada">Temporada</a><a href="#clasificacion">Clasificación</a><a href="#calendario">Calendario</a><a href="#goleadores">Goleadores</a><a href="#cronicas">Crónicas</a><a href="#breves">Breves</a>
</nav>
</header>
<main id="main">

<section class="hero" id="presentacion" aria-labelledby="t0">
<div>
<div class="kick">Presentación</div>
<h2 class="hl" id="t0">Nace el Celta de Vino: un escudo con denominación de origen</h2>
<div class="cols dc">
<p>Este año 2026 viene con novedad en los campos de fútbol 7: ha nacido el Celta de Vino. Un equipo que mezcla la pasión por los colores celestes con la sana costumbre de arreglar los partidos, y a veces las derrotas, alrededor de una buena copa.</p>
<p>Con una cruz de Santiago burdeos, una corona dorada y una copa de tinto en el centro del escudo, el club deja claro desde su fundación que aquí se viene a competir, pero también a disfrutar del tercer tiempo.</p>
<p>El equipo debuta en la Liga A+7, donde se enfrentará a otros nueve conjuntos en una competición que promete emoción, sudor y alguna que otra discusión arbitral. Esta web recogerá, jornada a jornada, las crónicas de cada partido.</p>
<p>Brindemos por la temporada: que la cosecha sea buena.</p>
</div></div>
<figure class="crest"><img src="/img/escudo.webp" width="420" height="515" alt="Escudo del Celta de Vino 2026: cruz de Santiago burdeos con corona dorada y una copa de tinto en el centro" decoding="async"><figcaption>Escudo oficial · Fundado en 2026</figcaption></figure>
</section>

<section class="sec" id="ficha" aria-labelledby="h-ficha"><h2 id="h-ficha">Ficha del club</h2>
<dl class="ficha">
<div><dt>Nombre</dt><dd>Celta de Vino</dd></div>
<div><dt>Fundación</dt><dd>2026</dd></div>
<div><dt>Modalidad</dt><dd>Fútbol 7</dd></div>
<div><dt>Competición</dt><dd>Liga A+7 · 10 equipos</dd></div>
<div><dt>División</dt><dd>4ª Guadalajara</dd></div>
<div><dt>Equipación local</dt><dd>{kit("h")} Azul y blanco</dd></div>
<div><dt>Equipación visitante</dt><dd>{kit("a")} Negro y azul</dd></div>
<div><dt>Escudo</dt><dd>Burdeos y oro</dd></div>
<div><dt>Instagram</dt><dd><a href="https://www.instagram.com/celtadevino.2026" target="_blank" rel="noopener">@celtadevino.2026</a></dd></div>
</dl>
<p class="more"><a href="{SRC}" target="_blank" rel="noopener">Consulta la competición completa en la web de la liga →</a></p>
</section>

{SEC_HIMNO}
<section class="sec" id="temporada" aria-labelledby="h-temp"><h2 id="h-temp">La temporada en cifras</h2>
<dl class="stats">{stats}</dl>
{proximo}
<ol class="form" aria-label="Resultados por jornada">{form}</ol>
</section>

{SEC_LIGA}
<section class="sec" id="cronicas" aria-labelledby="h-cron"><h2 id="h-cron">Crónicas de los partidos · de la más reciente a la más antigua</h2>
{j8}
{j7}
{j6}
{j5}
{j4}
<div class="grid">
{j3}
{j2}
{j1}
</div>
<div class="brev" id="breves"><b>Breves</b><br>El equipo ya tiene <a href="#himno">himno oficial</a>, «Domingos en el barro»: se publicó en su Instagram el 17 de noviembre. Balance tras {me["pj"]} {"jornada" if me["pj"] == 1 else "jornadas"}: {G} {"victoria" if G == 1 else "victorias"}, {E} {"empate" if E == 1 else "empates"} y {P} {"derrota" if P == 1 else "derrotas"} ({GF} goles a favor y {GC} en contra).</div>
</section>

</main>
<footer>© 2026 El Celta de Vino · Edición digital · Síguenos en <a href="https://www.instagram.com/celtadevino.2026" target="_blank" rel="noopener">Instagram</a></footer>
</div>

<dialog id="visor" aria-label="Visor de fotos"><div class="lb"><img src="/img/escudo.webp" alt=""><p></p>
<button class="x" type="button" aria-label="Cerrar">×</button><button class="pv" type="button" aria-label="Foto anterior">‹</button><button class="nx" type="button" aria-label="Foto siguiente">›</button></div></dialog>
<script src="/app.js" defer></script>
<script src="/goleadores.js" defer></script>
<script src="/pwa.js" defer></script>
</body>
</html>
'''
open(f"{PUB}/index.html", "w", encoding="utf-8").write(page)

# ficheros auxiliares
open(f"{PUB}/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
open(f"{PUB}/sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE}/</loc><lastmod>2026-12-19</lastmod></url></urlset>\n')
def mini(title, sub, msg):
    """Página auxiliar (404, sin conexión) con la misma cabecera, estilos e iconos que la portada."""
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · El Celta de Vino</title><meta name="robots" content="noindex"><meta name="theme-color" content="#f4efe4" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#1b1715" media="(prefers-color-scheme: dark)"><link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180"><link rel="manifest" href="/manifest.webmanifest"><script src="/theme.js"></script><link rel="stylesheet" href="/style.css"></head>
<body><div class="w"><h1><a href="/">El Celta de Vino</a></h1><p class="sub">{sub}</p><hr class="rule"><p class="c404">{msg}</p></div><script src="/pwa.js" defer></script></body></html>
'''
open(f"{PUB}/404.html", "w", encoding="utf-8").write(mini("Fuera de juego", "Árbitro, esto es fuera de juego",
    'Esa página no existe (o se la llevó el VAR). <a href="/">Volver a la portada →</a>'))
open(f"{PUB}/offline.html", "w", encoding="utf-8").write(mini("Sin conexión", "Partido suspendido por falta de cobertura",
    'No hay conexión y esta página no está guardada en el dispositivo. <a href="/">Volver a la portada →</a> (la última edición descargada se puede leer sin conexión).'))
print("ok", len(page))
