# -*- coding: utf-8 -*-
import json, re, sys

TR = [
(1494, "YUKI「¿¿Un gángster??? ¿Por qué alguien así iba a ser investigador de la Toan...?」"),
(1496, "SHINOBU"),
(1497, "Cuando lo detuvieron con 18 años por matar a un agente, lo condenaron a cadena perpetua,"),
(1498, "pero el jefe Sasame, viendo su capacidad física, su juicio y su concentración,"),
(1499, "hizo un trato con él."),
(1501, "YUKI「¿Un trato?」"),
(1503, "SHINOBU"),
(1504, "En resumen: en nombre del jefe Sasame, de la Oficina de Seguridad de la Capital,"),
(1505, "lo pusieron en libertad provisional bajo custodia de la Toan; a cambio, 65.700 horas"),
(1506, "trabajando aquí como investigador. Ese fue el trato."),
(1508, "YUKI「Doce horas al día... ¡¿durante 15 años?!」"),
(1510, "SHINOBU"),
(1511, "La probabilidad de que un investigador de la Toan sobreviva un año es del 60 % o menos."),
(1512, "Así que sobrevivir aquí 15 años es, en la práctica, trabajos forzados."),
(1514, "YUKI「Pobrecillo...」"),
(1516, "SHINOBU「Él dijo hace poco, verás..."),
(1518, "…“De pequeño, cuando vivía en el barrio marginal, matar a alguien para sobrevivir"),
(1519, "no me parecía nada raro, pero"),
(1520, "en realidad, un mundo en el que los pobres tienen que atacar a otros pobres para vivir"),
(1521, "me parece una locura.”"),
(1523, "Ha llegado a decir cosas así; a su manera, se lo toma en serio."),
(1524, "Eso es lo que pienso.」"),
(1526, "YUKI「Sí, profesor Shinobu. Al oírle, me he quedado tranquila... de verdad.」"),
(1528, "SHINOBU「¿!?」"),
(1530, "Shinobu nota mi presencia y se gira hacia mí."),
(1532, "SHINOBU「¡Murakumo! ¡Escuchar a escondidas no está bien!」"),
(1534, "MURAKUMO"),
(1535, "No diga cosas que suenan tan mal, ¿eh?"),
(1536, "Cierto, algo se me ha colado... Y, sobre todo, no vaya"),
(1537, "por ahí contando mis secretos, ¿eh?"),
(1539, "Miro de reojo a Yuki y, no sé por qué, se pone roja como un tomate y baja la vista."),
(1541, "SHINOBU"),
(1542, "¡Oye, Murakumo! ¡Y déjate de eso: el número de ADN del culpable"),
(1543, "ya está identificado! ¡Ven aquí!"),
(1545, "Y una vez más, Shinobu me agarra de mi preciosa oreja y me lleva"),
(1546, "a rastras a la unidad forense."),
(1548, "MURAKUMO「¡Shinobu, la oreja! ¡La oreja! ¡Ay! ¡Ay! ¡Ay! ¡Ay! ¡Que me duele!」"),
(1549, "{1A}Shinobu me mira con una sonrisita mientras me froto la oreja."),
(1551, "MURAKUMO「Shinobu, si sigue sonriendo así, se le van a multiplicar las arruguitas.」"),
(1553, "SHINOBU「Vaya, vaya. Así que disimulas la vergüenza con una resistencia discreta.」"),
(1555, "MURAKUMO"),
(1556, "¿Y yo por qué iba a estar avergonzado?"),
(1557, "Y además, da grima. Esa sonrisita suya"),
(1559, "SHINOBU"),
(1560, "Para ser tú, has ido paso a paso, sin lanzarte"),
(1561, "de golpe. Eso ya es todo un logro ☆"),
(1563, "MURAKUMO「?????」"),
(1565, "Ella deja de reír y se me recuesta encima con cara de niña mimada..."),
(1567, "SHINOBU"),
(1568, "Me daría pena no poder acostarme más contigo, pero"),
(1569, "si es para Yuki-chan, hasta podría cederte... es broma."),
(1571, "MURAKUMO「No soy un objeto, eso de ceder o no ceder..."),
(1572, "¡Y además! ¿Te crees que mi amor desbordante se conforma"),
(1573, "con una sola chica...?"),
(1575, "¡Ayayayayayayayayayay! ¡Que me duele, Shinobu!」"),
(1577, "Shinobu me pellizca las mejillas con las dos manos y tira de ellas."),
(1579, "SHINOBU"),
(1580, "¡Venga, coge esto y lárgate! Si haces llorar a esa chica,"),
(1581, "¡no te lo voy a perdonar!"),
(1583, "Así que la conversación ha seguido sin mí, ¿eh?"),
(1584, "Después de que Shinobu me entregara, muy amablemente, los datos del ADN del culpable,"),
(1585, "decidí ir al departamento de información."),
(1586, "{1A}Salgo tambaleándome de la unidad forense y, desde el otro extremo del pasillo,"),
(1587, "Kenzou me llama a voces."),
(1589, "KENZO「¡Eh, Murakumo! Ven un momento, tengo que hablar contigo.」"),
(1591, "??? ¿Que Kenzou me llame a mí? ¿A qué viene esto?"),
(1592, "Uy... no será que se ha descubierto gay y quiere invitarme a una cita. (Delirio mío)"),
(1593, "MURAKUMO"),
(1594, "¿Qué pasa, Ken-chan? ☆ Yo soy normal, así que si me pides"),
(1595, "el culo, ya te puedes olvidar."),
(1597, "En el pasillo de la Toan, le hago a Kenzou mi pose provocativa de siempre."),
(1599, "KENZO"),
(1600, "¡Tú! ¡No hagas esas cosas en un lugar sagrado de trabajo! Y no me hagas"),
(1601, "repetirlo: ¡deja de llamarme “Ken-chan”!"),
(1602, "...¿¡Por qué le llaman mujeres a un tipo tan afeminado como este!?"),
(1604, "MURAKUMO「¿Una mujer? ¿Quién? ¿Quién? ¿Quién? ¿Quién? ¿Quién? Venga, ¿quién era?」"),
(1606, "KENZO"),
(1607, "¡Basta ya! No te me pegues, que eres un pesado."),
(1608, "Una mujer que dice llamarse Inaba quiere hablar contigo sin falta;"),
(1609, "dice que quiere verte esta tarde en el patio del hospital."),
(1611, "KENZO「Murakumo, una detrás de otra... ¿ahora una enfermera?」"),
(1613, "MURAKUMO「Te doy envidia, ¿a que sí?」"),
(1615, "KENZO「¡Qué envidia ni qué niño muerto!」"),
(1617, "Dejo a Kenzou plantado y me dirijo al departamento de información."),
(1618, "{1A}Al llegar al departamento de información, Yuki está absorta en sus pensamientos con cara de niña."),
(1619, "Con la mejilla apoyada en la mano, se la ve adorable."),
(1621, "MURAKUMO「¡Yuki-chan! ☆ ¡Ya tenemos el número de ADN del culpable!」"),
(1623, "YUKI"),
(1624, "¡Ah! ¡Sí! Ahora mismo lo preparo."),
(1625, "...Oiga, Kandori-senpai me ha contado que lo de la mafia"),
(1626, "también salió limpio, ¿verdad?"),
(1628, "MURAKUMO「Sí. Tampoco hay ni rastro de la mafia del lado de la víctima...」"),
(1630, "...Así que, como decía el jefe, ¿lo sospechoso será el hospital Kusanagi y los radicales...?"),
(1631, "Me he quedado con una cara seria impropia de mí."),
(1633, "YUKI"),
(1634, "¡Murakumo! ¡En una investigación, los callejones sin salida son lo normal!"),
(1635, "¡Encontremos al culpable entre los dos!"),
(1637, "...Yuki, que creyó que me había desanimado, me animó."),
(1638, "Yo no estaba desanimado, la verdad,"),
(1639, "pero su amabilidad me alegró un poquito."),
(1641, "MURAKUMO"),
(1642, "Tienes razón. Este caso lo vamos a resolver entre los dos."),
(1643, "Y lo de antes... ¡¿no son las mismas palabras que te dije ayer?!"),
(1645, "Yuki se sonroja, muerta de vergüenza,"),
(1646, "y saca un poquito la lengua, roja como una cereza, con una risita pícara..."),
(1648, "YUKI"),
(1649, "Ya está listo. Indíqueme los datos y el área de búsqueda."),
(1650, "Señor Murakumo."),
(1652, "MURAKUMO"),
(1653, "Para empezar, pasemos revista a los que tienen antecedentes."),
(1654, "Y busca también radicales y terroristas."),
(1656, "YUKI「¿También radicales y terroristas?」"),
(1658, "Ella va accediendo a varios sistemas centrales de la policía a la vez..."),
(1660, "YUKI"),
(1661, "¡Bien! ¡Ha salido! A la primera."),
(1662, "Lo pongo en pantalla."),
(1663, "{1A}【Resultado de la búsqueda】"),
(1664, "Nombre: Izumo Fubuki   Sexo: mujer   Edad: 27 años"),
(1665, "Domicilio: desconocido"),
(1666, "Ocupación: exgeneral de división de las Fuerzas Expedicionarias Internacionales, Cuerpo Blindado, Unidad Especial de Combate Terrestre"),
(1668, "【Observaciones】"),
(1669, "Tras retirarse de las Fuerzas Expedicionarias Internacionales, se unió al grupo radical"),
(1670, "“UIA Ala de Hielo”, opuesto al Proyecto Uroboros, y sigue en él a día de hoy."),
(1672, "Por el intento de voladura del edificio del Gobierno Metropolitano de Shinjuku, el asalto a la Agencia de Desarrollo Espacial y otros cuatro casos"),
(1673, "se la busca en todo el país..."),
(1675, "YUKI"),
(1676, "Murakumo, si hablamos de la UIA Ala de Hielo,"),
(1677, "es un grupo que hace desde atentados con bomba hasta asesinatos de personalidades, ¿verdad?"),
(1679, "MURAKUMO"),
(1680, "Si está metido en este caso de la bodidroga,"),
(1681, "es un problema serio."),
(1683, "...¿Será que el jefe lo sabía desde el principio, que había terrorismo detrás?"),
(1685, "YUKI"),
(1686, "M-Murakumo,"),
(1687, "¡m-mira esto! ¡Lea el resto de las observaciones!"),
(1689, "...Durante su busca y captura, se resistió a la identificación de un agente."),
(1690, "El agente, temiendo por su vida, no tuvo más remedio que abatirla a tiros..."),
(1692, "MURAKUMO「¿Abatida? ¡¿Está muerta?! ¡¿Y la fecha es de hace tres meses?!」"),
(1694, "YUKI「Otra vez en un callejón sin salida...」"),
(1696, "MURAKUMO"),
(1697, "No. Puede que, aunque parezca mentira, sea la pista principal."),
(1698, "¿Me das los datos detallados de la muerte de Izumo Fubuki?"),
(1700, "...Izumo Fubuki, en busca y captura, fue localizada en el bloque D del antiguo distrito costero de Arakawa,"),
(1701, "cerca del hotel internacional Urawa. Se resistió a la identificación de un agente."),
(1702, "Mató a uno e hirió a otros dos, uno grave y otro leve. No hubo más remedio que disparar..."),
(1704, "...Falleció en el cercano hospital Kusanagi..."),
(1706, "YUKI「Otra vez el hospital Kusanagi.」"),
(1708, "MURAKUMO"),
(1709, "La víctima y el culpable acaban los dos en el hospital Kusanagi."),
(1710, "Y encima se dice que el director está relacionado con un grupo terrorista."),
(1711, "Voy a volver allí una vez más."),
(1713, "YUKI「Le consigo una cita ahora mismo.」"),
(1715, "Así que decidí ir a ese sitio, donde estaban aquel médico tan grosero y su secretaria."),
(1716, "{1A}Al llegar a la entrada del hospital Kusanagi, la bella secretaria en persona ha salido a recibirme."),
(1717, "Sonríe, pero con los ojos no."),
(1719, "REIKO「¿Y esta vez qué se le ofrece?」"),
(1721, "MURAKUMO"),
(1722, "Verá, es una historia muy curiosa."),
(1723, "Una persona con el mismo número de ADN que el culpable de este caso"),
(1724, "falleció en este hospital hace tres meses."),
(1726, "REIKO「Vaya, vaya. ¿Así que los de la Toan también se dedican a cazar fantasmas?」"),
(1728, "MURAKUMO「Si hace falta... (sonrisita)"),
(1730, "REIKO「Por aquí, haga el favor.」"),
(1732, "La bella secretaria me guía por delante. Vaya culo tiene, madre mía."),
(1733, "Si encima tuviera buen carácter..."),
(1734, "Me quedo embobado mirándola ☆ (fiuu, fiuu)"),
(1736, "YUKI「Murakumo」"),
(1738, "De pronto, a mi espalda suena la voz de Yuki-chan..."),
(1739, "{1A}MURAKUMO「¡Ah, ah! ¡Yo no me estaba quedando mirando ningún culo! (sudor, sudor, sudor)"),
(1741, "YUKI「Perdona... ¿el qué del culo?」"),
(1743, "MURAKUMO"),
(1744, "Ah, no, nada de nada ☆"),
(1745, "Por cierto, ¿qué haces aquí?"),
(1747, "YUKI「El jefe me ha dicho que te trajera la radio, que te la habías olvidado.」"),
(1749, "Saca la radio con una sonrisa de oreja a oreja..."),
(1750, "Verla reír con tanta inocencia me hace sentir un poco culpable."),
(1752, "MURAKUMO「Ah... gracias...」"),
(1754, "Oigo a Reiko reírse por lo bajo a mi espalda."),
(1755, "REIKO"),
(1756, "El doctor Kusanagi está muy ocupado, así que seré yo quien le"),
(1757, "atienda."),
(1759, "Nos tiende unos documentos a Yuki y a mí, sentados en el sofá del despacho del director."),
(1761, "REIKO「Es la copia del historial de la persona que buscaban.」"),
(1763, "MURAKUMO「Desde luego, muerta está.」"),
(1765, "REIKO「El cuerpo de esta persona ya ha sido incinerado.」"),
(1767, "YUKI"),
(1768, "¡No puede ser! ¡Tiene que haber algún secreto!"),
(1769, "¡El cotejo de ADN coincide en más del 95 %"),
(1770, "con Izumo Fubuki!"),
(1772, "Reiko la mira con una sonrisita, como burlándose de la emoción de Yuki."),
]

batch = json.load(open("work/src/batch_06.json", encoding="utf-8"))
recs = batch["records"]
ids = batch["ids"]

assert len(TR) == len(ids) == 190, (len(TR), len(ids))
errs = []
for (tid, txt), rec in zip(TR, recs):
    if tid != rec["id"]:
        errs.append(f"orden: {tid} != {rec['id']}")
        continue
    if rec["kind"] == "nombre":
        if "「" in txt or "」" in txt or "\t" in txt:
            errs.append(f"{tid}: nombre con comillas/tab")
        if txt != rec.get("name_es"):
            errs.append(f"{tid}: nombre {txt!r} != {rec.get('name_es')!r}")
        if txt.endswith("."):
            errs.append(f"{tid}: nombre con punto")
    else:
        c = rec.get("closer")
        if c == "bf" and not txt.endswith("」"):
            errs.append(f"{tid}: bf sin cierre")
        if c == "5c65" and txt.endswith("」"):
            errs.append(f"{tid}: 5c65 con cierre")
        if rec.get("embedded_speaker_es"):
            pre = rec["embedded_speaker_es"] + "「"
            body = txt.replace("{1A}", "", 1)
            if not body.startswith(pre):
                errs.append(f"{tid}: no empieza por {pre}")
        if rec.get("after_name_es"):
            if "「" in txt or "」" in txt:
                errs.append(f"{tid}: after_name con comillas de replica")
            if txt.startswith(rec["after_name_es"]):
                errs.append(f"{tid}: after_name repite nombre")
    if "\t" in txt or "\n" in txt:
        errs.append(f"{tid}: tab/salto")
    if re.search(r"[\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]", txt):
        errs.append(f"{tid}: caracter japones")
    for m in re.findall(r"\{[0-9A-F]{2}\}", rec.get("ja", "")):
        if m not in txt:
            errs.append(f"{tid}: falta marca {m}")
    if any(x in txt for x in ["«", "»", "–", "—"]):
        errs.append(f"{tid}: caracter prohibido")

if errs:
    print("\n".join(errs))
    sys.exit(1)

with open("work/src/es_block9.tsv", "w", encoding="utf-8", newline="\n") as f:
    for tid, txt in TR:
        f.write(f"{tid}\t{txt}\n")
print("OK", len(TR))
