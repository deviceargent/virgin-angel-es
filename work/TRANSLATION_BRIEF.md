# Brief de traducción — Virgin Angel (PC-98) al español

Traducción **headless**: no se prueba en el emulador en esta fase. La
verificación visual se hará después, a mano. Tu trabajo es producir texto
español fiel, natural y codificable por el importador.

## Qué recibes

Un archivo `work/src/batch_NN.json` con:

- `records`: la lista de registros que debes traducir. Cada uno tiene:
  - `id`: número de registro (no lo cambies).
  - `kind`: `texto` (diálogo/narración) o `nombre` (nombre del hablante).
  - `ja`: el japonés original.
  - `closer`: solo en `texto`: `bf`, `5c65` o `none` (ver reglas).
  - `controls`: marcas de control como `{1A}` que debes conservar.
  - `embedded_speaker_ja` / `embedded_speaker_es`: cuando el propio registro
    empieza por el nombre y `「` (p. ej. `ムラクモ「...`).
  - `after_name_ja` / `after_name_es`: cuando el registro es la réplica que
    sigue a un registro `nombre` separado. El motor ya dibuja `NOMBRE「`, así
    que tú escribes **solo el cuerpo**.
  - `name_es` (solo `nombre`): forma española ya acordada del nombre.
- `context_before` / `context_after`: registros vecinos para entender la
  escena. **No los traduzcas** ni los incluyas en la salida.

## Qué entregas

Un archivo `work/src/es_blockN.tsv` (mismo `N` que el lote), UTF-8, **una
línea por registro**, en el mismo orden:

```
75<TAB>MURAKUMO「Buenas, agentes. Gracias por el trabajo ☆」
77<TAB>AGENTE「…………………」
79<TAB>Me ignoraron después de elogiar su esfuerzo... (encogido)
```

- Exactamente los `id` del lote, ni uno más ni uno menos.
- Sin cabecera, sin líneas vacías, sin comentarios, sin bloques de código.
- El texto no puede contener tabuladores ni saltos de línea.
- No devuelvas la traducción en la respuesta del chat: **escribe el archivo**
  con la herramienta de escritura. En tu respuesta final basta con decir
  «hecho» y el número de líneas.

## Reglas de formato (obligatorias)

1. **Idioma**: español de España, natural, registro noir/ciberpunk. Narración
   de Murakumo en primera persona, informal. Diálogo con `tú`.
2. **Contenido adulto**: no censures ni suavices. Traduce el sentido real,
   incluido el lenguaje sexual o violento, con naturalidad literaria.
3. **Nombres**: usa el glosario. No traduzcas los sufijos honoríficos:
   `Ken-chan`, `Yuki-chan`.
4. **`nombre`**: escribe **solo el nombre**, sin `「` ni `」`, sin puntuación.
   Usa `name_es` si viene; si no, aplica el glosario.
5. **`texto` con `embedded_speaker_ja`**: escribe `NOMBRE「cuerpo` usando
   `embedded_speaker_es`. El `「` es obligatorio.
6. **`texto` con `after_name_ja`**: escribe **solo el cuerpo**, sin nombre y
   sin `「` inicial (el motor ya lo dibuja). No repitas el nombre.
7. **Cierre de réplica** según `closer`:
   - `bf`: el original lleva `」` explícito. **Termina tu texto con `」`.**
   - `5c65`: el importador añade el cierre. **No termines con `」`** (se
     duplicaría).
   - `none`: sin cierre automático. Si el original abre `「` y lo cierra,
     incluye `」`; si es narración, no añadas comillas de réplica.
8. **Marcas de control** (`{1A}`, `{14}`, `{23}`, `{24}`, `{25}`, `{09}`,
   `{21}`, `{22}`): cópialas **exactamente** y en la misma posición relativa
   (casi siempre al principio). No las traduzcas ni las elimines.
9. **Puntuación**: usa `“ ”` para citas dentro de la narración, `…` para
   suspensos, `☆`/`♪` si están en el original. No uses `« »`, `–` ni `—`
   (no son codificables). Puedes usar `-` normal. **Tampoco uses `º` ni `ª`**
   (U+00BA/U+00AA no existen en CP932): escribe `núm.`, `primero`, etc.
10. **No añadas notas** del traductor, ni aclaraciones, ni el japonés entre
    paréntesis. Solo el texto que se muestra en pantalla.
11. **No hagas line breaks**: el importador ajusta a 34 celdas.
12. Si una línea japonesa está truncada o es ininteligible, traduce lo que se
    pueda ver de forma coherente con el contexto; no dejes la línea vacía.

## Glosario

| Japonés | Español |
|---|---|
| ムラクモ | MURAKUMO (Amano Murakumo) |
| ケンゾウ / ケンちゃん | KENZO / Ken-chan |
| ユキ | YUKI |
| シノブ / シノフ | SHINOBU |
| レイコ | REIKO |
| ササメ | SASAME (el jefe de la máscara) |
| クサナギ | KUSANAGI |
| ヒナムラ | HINAMURA |
| マミ | MAMI |
| ミサ | MISA |
| ゴリ | GORI |
| スネイク / スネーク | SNAKE |
| シカクラ | SHIKAKURA |
| カンドリ | KANDORI |
| 女 | MUJER |
| 娘 | CHICA |
| 警官 | AGENTE |
| 警備員Ａ / Ｂ | GUARDIA A / B |
| ホームレスＡ / Ｂ / Ｃ | VAGABUNDO A / B / C |
| ？？？ | ??? |
| トーアン / 都安 | Toan (Oficina de Seguridad de la Capital) |
| 首都高速 | autopista metropolitana |
| 新木場 | Shinkiba |
| ルート３５７ | ruta 357 |
| ビックバード | Big Bird |
| １３号地スラム街 | barrio marginal del Distrito 13 |
| ２４時間空港 | aeropuerto 24 h |
| 無音ジェット | reactor silencioso |
| 人工工業島郡 | islas industriales artificiales |
| 汚水 | aguas residuales |
| スモッグ | smog |
| 能面局長 | el jefe de la máscara |
| 局長 | jefe / comisario |
| 現場 | escena del crimen |
| 謹慎 | suspensión |
| タクシー | taxi |
| 制服警官 | agentes uniformados |
| 無線 | radio |
| 現場検証 | inspección del lugar |
| 解剖 | autopsia |
| 被疑者 | sospechoso |
| 容疑者 | sospechoso |
| 被害者 | víctima |
| 死体 | cadáver |
| 殺人 | asesinato |
| 麻薬 | droga |
| バイオドラッグ | biodroga |
| 臓器 | órgano |
| 売春 | prostitución |
| ヤクザ | yakuza |
| 暴力団 | banda |
| 刑事 | detective |
| 課長 | jefe de sección |
| 本部 | central |
| 病院 | hospital |
| 学校 | escuela |
| ホテル | hotel |
| アパート | apartamento |
| コンピュータ | ordenador |
| データ | datos |
| プログラム | programa |
| システム | sistema |

## Tono de referencia (bloques ya aprobados)

```
0  Son las 0:50. Bajo de la autopista por el acceso de Shinkiba.
1  Por la ruta 357 conduzco hacia el lugar desde el que me llamaron.
4  Aaah... justo cuando estaba suspendido, y me haces venir hasta el amanecer.
12 MURAKUMO「¡Hola!」
15 ¡Murakumo! ¡Eso no es forma de saludar!
20 Me llamo Amano Murakumo.
21 Soy investigador de la “Toan”, la Oficina de Seguridad de la Capital.
35 ¡Tú! ¡Te he dicho que dejes de llamarme “Ken-chan”!
```

## Lista de comprobación antes de escribir

- [ ] Están todos los `id` del lote, en orden, uno por línea.
- [ ] Ningún `nombre` lleva `「`/`」`.
- [ ] Las réplicas `bf` acaban en `」`; las `5c65` no.
- [ ] Las réplicas tras `nombre` no repiten el nombre.
- [ ] Las marcas `{XX}` están todas.
- [ ] No queda japonés ni texto entre corchetes.
- [ ] No hay tabuladores, saltos de línea ni comillas tipográficas rotas.
