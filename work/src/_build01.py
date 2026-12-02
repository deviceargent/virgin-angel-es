# -*- coding: utf-8 -*-
import json, re, sys

T = {
75: "MURAKUMO「Buenas, agentes. Gracias por el trabajo ☆」",
77: "AGENTE「…………………」",
79: "Les he venido a agradecer el esfuerzo y me ignoran... (cabizbajo)",
81: "Bueno, que la Policía Metropolitana no ve con buenos ojos a la Toan,",
82: "¡lo tengo claríiiisimo!",
84: "MURAKUMO",
85: "Vaya, vaya. A ese taxi le falta la puerta del asiento trasero,",
86: "el capó tiene un buen bollo... está hecho un desastre...",
87: "y encima está lleno de sangre... Ay, qué asco.",
89: "Visto desde lejos, entre los agentes hay un hombre de traje y corbata con cara de máscara noh.",
90: "¡Parece que me ha visto! Le veo alzar la mano despacio, con un movimiento fluido.",
92: "MURAKUMO「¡Ah, jefe, ahí estaba! ¡Ahora voy!」",
93: "(Ay, ay... me ha pillado...)",
94: "{1A}Me puse en marcha hacia la escena del crimen, dando tumbos.",
95: "Esta zona está entre Big Bird y las islas industriales artificiales: el “barrio marginal del Distrito 13”,",
96: "así llaman a este tramo de la ruta 357.",
98: "Me abrí paso entre los agentes que dirigían el tráfico y llegué hasta el taxi",
99: "de la escena del crimen.",
101: "MURAKUMO「Vaya, vaya...」",
103: "El taxi apuntaba hacia Big Bird.",
104: "El asiento trasero había sido arrancado.",
105: "El capó está muy abollado y en el hueco se acumula algo rojo y negro.",
107: "MURAKUMO「Ah, perdón, soy de la Toan.」",
109: "Cuando intenté colarme por la fuerza, un agente me taladró con la mirada.",
110: "……Total, la Toan no le cae nada bien a la Metropolitana ☆",
111: "{1A}MURAKUMO「¡Ah, jefe! ¡Murakumo ha llegado!」",
113: "El jefe, de traje y corbata y con su cara de máscara noh, me lanza una mirada de reojo,",
114: "mientras un reactor silencioso despega del aeropuerto 24 h y cruza el cielo.",
115: "{1A}SASAME「Llegas tarde, Murakumo.」",
117: "Ese es Sasame Jousetsu, el ideólogo de la creación de la Oficina de Seguridad de la Capital",
118: "y el hombre que dirige ese hatajo de mala fama conocido como “Toan”.",
120: "En algunos sectores de la Metropolitana,",
121: "muchos murmuran que la Toan es la organización privada del jefe Sasame.",
122: "……Bueno, tampoco van muy desencaminados...",
124: "MURAKUMO",
125: "¡Cómo que llego tarde! El que debería estar enfadado soy yo.",
126: "¡No hay derecho a llamarme a medianoche, tres segundos después de que se me levante la suspensión!",
128: "SASAME",
129: "Deberías saber ya que tu suspensión quedaba levantada",
130: "a las 0:00 de hoy.",
132: "MURAKUMO「……Ugh.」",
134: "SASAME",
135: "Y que, como subordinado, trabajarás 65.700 horas sin condiciones",
136: "ya consta en el contrato que firmaste conmigo para obtener la libertad.",
138: "Pensé en sacarle la lengua como un crío, pero lo dejé estar.",
139: "En fin, no pienso discutir con el hombre que con una sola llamada convoca",
140: "a la “unidad de asalto especial” de la que presume la Metropolitana.",
142: "MURAKUMO",
143: "¡Bah! He llegado tarde porque había tres obras de excavación y",
144: "me he quedado atrapado en todas (ejem).",
146: "SASAME",
147: "En la ruta que has seguido hasta aquí no hay ninguna obra prevista.",
148: "Y tu “excavación” era con una pelirroja, tú solo, ¿verdad, Murakumo?",
150: "¡¿Cómo diablos sabe eso?! ¡Maldito jefe de la máscara!",
152: "MURAKUMO",
153: "Je, je. Y, dejando eso aparte, ¿el caso de hoy también va de biodroga",
154: "o qué?",
156: "SASAME",
157: "Yo diría que la mujer asesinada era biodroga.",
158: "Por consiguiente, nuestra unidad, la Sección de Derechos Humanos de la Toan,",
159: "se hará cargo de la investigación.",
161: "……¿Que se encarga? ¡¿Y lo dice tan pancho?! Seguro que nos ha quitado",
162: "el caso por las bravas... Por eso la Metropolitana nos odia.",
164: "MURAKUMO「Entonces, vamos a conocer a la chica ☆」",
166: "El jefe ordena a un agente uniformado que levante la sábana de la camilla.",
167: "El agente palidece y aparta la cara.",
169: "MURAKUMO",
170: "Vaya, vaya. Menuda belleza.",
171: "Aunque para una cita nocturna, me lo pensaría.",
173: "La víctima lleva solo una faja llamativa y medias: un cuerpo estupendo,",
174: "pero le han machacado la cara a golpes hasta abrirla como una granada.",
175: "Y entre el líquido rojo y negro que despide un hedor, hay algo blanco",
176: "pegado a ella...",
178: "SASAME",
179: "La víctima es una mujer de unos 23 años. No lleva nada que la identifique.",
180: "La hora estimada de la muerte ronda las 23:20;",
181: "la causa, un golpe en la sien.",
183: "MURAKUMO「Más que un golpe, yo diría que la han pulverizado.」",
185: "SASAME",
186: "El taxi en el que iba la víctima fue asaltado mientras esperaba en un semáforo",
187: "y, tras violarla sobre el capó, la mataron a golpes;",
188: "eso es lo que dicen los testigos...",
190: "Miro hacia donde señala el jefe: cuatro o cinco vagabundos están siendo",
191: "interrogados por Kenzo.",
193: "MURAKUMO「Entonces... ¿ellos se quedaron mirando cómo la violaban en público?」",
195: "SASAME",
196: "Deberíamos dar gracias de que al menos no se pusieran a",
197: "violar el cadáver.",
199: "Desde luego. Últimamente abundan los necrófilos que disfrutan violando",
200: "cadáveres. Si solo miraron, no será delito.",
202: "MURAKUMO「¡¿Si había testigos, quiere decir que vieron al culpable?!」",
203: "{1A}MURAKUMO「Entonces ellos saben qué clase de hombre es el asesino.」",
205: "SASAME",
206: "Pues parece que la asesina es una mujer.",
207: "Una mujer corpulenta, de unos 27 o 28 años y 180 centímetros.",
208: "Por lo visto, rubia y con el pelo largo.",
210: "MURAKUMO「¡¿Una mujer?!」",
212: "SASAME",
213: "Aunque, con casos como el tuyo, no se puede juzgar por las apariencias...",
214: "Además, al parecer llevaba el rostro oculto tras unas gafas de sol.",
216: "MURAKUMO",
217: "¿Una mujer violando a otra? Vaya espectáculo debió de ser.",
218: "Ah, por cierto, ¿dónde está el taxista?",
220: "SASAME",
221: "Parece que huyó justo después del ataque.",
222: "Sobre el conductor y los vagabundos, Kenzo te dará",
223: "un informe detallado.",
225: "SASAME「Y bien, al ver esta herida mortal, ¿no se te ocurre nada?」",
227: "MURAKUMO「……¡E-esto es...!」",
229: "La sien de la mujer presenta un hundimiento de cinco o seis centímetros de diámetro,",
230: "que parece la marca de un puño.",
232: "MURAKUMO「Según los vagabundos, la asesina mató a la víctima a puñetazos.」",
234: "MURAKUMO「Ni con potenciadores musculares se puede hacer algo tan de cómic.」",
236: "SASAME「Asombrosa fuerza física.」",
238: "MURAKUMO",
239: "Jefe, antes también hubo un caso de alguien muerto a golpes así.",
240: "Si no recuerdo mal, fue cuando se descontroló una combat doll del ejército.",
242: "SASAME",
243: "Cierto, una combat doll tendría fuerza suficiente para eso;",
244: "pero los modelos actuales solo repiten un programa fijo",
245: "o hacen fuego automático. Poco más.",
247: "MURAKUMO",
248: "Desde luego, una combat doll no se pondría a violar a nadie",
249: "en público, ¿eh?",
250: "MURAKUMO",
251: "Jefe, para dejarle la cara hecha papilla como si fuera barro",
252: "y que hasta Picasso se sorprendiera,",
253: "¿qué arma habrán usado?",
255: "SASAME「Murakumo, mira esta sien.」",
257: "La herida mortal tiene una marca de cinco o seis centímetros, como de un puño.",
259: "MURAKUMO",
260: "¿Eh? ¿Y qué gorila ha hecho",
261: "una cosa tan de cómic?",
263: "SASAME",
264: "Según los vagabundos, no fue un gorila, sino una mujer de 27 o 28 años",
265: "y 180 centímetros. Rubia, con melena larga",
266: "y la cara oculta tras unas gafas de sol.",
267: "Aunque hay casos como el tuyo.",
269: "MURAKUMO「Ya hubo antes un asesinato tan salvaje...」",
271: "SASAME",
272: "¿Te refieres al incidente de la combat doll que se descontroló?",
273: "……Cierto es que en cuanto a potencia sería posible, pero",
274: "¿de verdad crees que la IA que llevan ahora se pondría a violar en público?",
276: "MURAKUMO",
277: "Bueno, la verdad es que con la IA de las combat doll actuales",
278: "solo pueden repetir un programa fijo o disparar en automático;",
279: "no hay más.",
280: "SASAME",
281: "En cualquier caso, el método del asesinato es algo que espero que",
282: "vosotros, los investigadores, logréis aclarar.",
284: "Tss. Cuando habla así, seguro que se ha dado cuenta de algo.",
285: "¡Así es el jefe!",
287: "El jefe da instrucciones a un agente uniformado para que se lleven a la víctima en camilla.",
289: "SASAME",
290: "En cualquier caso, una mujer que al parecer era biodroga ha sido violada y asesinada,",
291: "y la culpable huyó en moto hacia la zona de la antigua bahía de Arakawa...",
292: "……Murakumo.",
293: "A los perros sin collar hay que cazarlos.",
295: "MURAKUMO「…………………」",
297: "SASAME",
298: "He pedido a Shinobu, de Criminalística, que haga el análisis de biodroga",
299: "y la reconstrucción del rostro.",
301: "MURAKUMO",
302: "……Jefe, los que violan en público a una biodroga",
303: "tienen que ser la mafia, ¡seguro!",
304: "Seguramente es un escarmiento para las call girls que se escapan",
305: "de la zona de sexo libre que hay por aquí. Seguro.",
307: "SASAME「Tú dices lo mismo que Kenzo y Kandori.」",
309: "El jefe alza la vista hacia la luna que flota sobre el “Hotel Internacional Urawa”,",
310: "a lo lejos, y murmura.",
312: "MURAKUMO「Si apretamos a un matón de la mafia, sabremos cómo la mataron ☆」",
314: "SASAME「……Por mi parte, prefiero poner mis esperanzas en vosotros, los investigadores...」",
316: "Jefe, habla con evasivas...",
318: "SASAME「Mañana haremos los interrogatorios detallados. ¿Alguna otra pregunta?」",
320: "MURAKUMO「No...」",
322: "Desde el otro lado se acerca la señora Kandori, compañera de Derechos Humanos de la Toan.",
324: "KANDORI「Jefe, ha llegado la grúa.」",
326: "SASAME「Ah, ¿sí?」",
328: "El jefe se vuelve hacia Kandori.",
329: "¡Es mi oportunidad! ¡Mientras el jefe está distraído, largo de aquí!",
331: "Sin hacer ruido, me escabullí de la escena del crimen...",
333: "Para intentar ligar con alguna chica en otro bar de drogas,",
334: "decidí largarme de aquel lugar que apestaba a sangre.",
335: "{1A}Al final, la radio del jefe empezó a dar problemas y me quedé en el bar de drogas",
336: "hasta el amanecer, pero no pesqué a ninguna chica que mereciera la pena.",
337: "A regañadientes, me dirigí al edificio central de la Oficina de Seguridad de la Capital,",
338: "desde el que se ve el edificio del gobierno metropolitano de Shinjuku, en la avenida Meiji.",
339: "{1A}Al abrir la puerta de Derechos Humanos de la Toan, no había nadie salvo el jefe.",
340: "Aunque, contándome a mí, en esta sección solo hay cuatro investigadores.",
342: "Algunos, como Kenzo o Kandori, tras causar violencia y problemas",
343: "quedaron fuera de la policía y del ejército; y también hay casos como el mío:",
344: "criminales con cadena perpetua a los que el jefe entrenó y añadió al equipo.",
}

d = json.load(open('work/src/batch_01.json', encoding='utf-8'))
recs = d['records']
ids = d['ids']

errs = []
if [r['id'] for r in recs] != ids:
    errs.append('orden de ids distinto')
if set(T) != set(ids):
    errs.append('faltan/sobran ids: %s' % (set(ids) ^ set(T)))

lines = []
for r in recs:
    i = r['id']
    t = T[i]
    if '\t' in t or '\n' in t:
        errs.append('%d: tabulador/salto' % i)
    if re.search(r'[\u3040-\u30ff\u3400-\u9fff]', t):
        errs.append('%d: japones residual' % i)
    for bad in ('«', '»', '–', '—'):
        if bad in t:
            errs.append('%d: caracter prohibido %s' % (i, bad))
    for c in r.get('controls', []):
        if c not in t:
            errs.append('%d: falta control %s' % (i, c))
    if r['kind'] == 'nombre':
        if '「' in t or '」' in t:
            errs.append('%d: nombre con comillas' % i)
        if t != r.get('name_es'):
            errs.append('%d: nombre distinto de name_es' % i)
    else:
        if r.get('embedded_speaker_es'):
            pre = r['embedded_speaker_es'] + '「'
            body = t
            for c in r.get('controls', []):
                if body.startswith(c):
                    body = body[len(c):]
            if not body.startswith(pre):
                errs.append('%d: no empieza por %s' % (i, pre))
        if r.get('after_name_es'):
            if '「' in t or '」' in t:
                errs.append('%d: after_name con comillas' % i)
            if t.startswith(r['after_name_es']):
                errs.append('%d: after_name repite nombre' % i)
        cl = r.get('closer')
        if cl == 'bf' and not t.endswith('」'):
            errs.append('%d: bf sin cierre' % i)
        if cl == '5c65' and t.endswith('」'):
            errs.append('%d: 5c65 con cierre' % i)
    lines.append('%d\t%s' % (i, t))

if errs:
    print('ERRORES:')
    for e in errs:
        print(' -', e)
    sys.exit(1)

open('work/src/es_block4.tsv', 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print('OK lineas:', len(lines))
