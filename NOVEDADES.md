**En pruebas: espera fallos. Haz una copia de tus partidas guardadas antes de probar.**

Abre el launcher y pulsa **Actualizar**. Si no lo tienes, descarga `RequiemMultiplayer.exe`. Todos los jugadores necesitáis la misma versión.

## Nuevo en la 1.3.2: tu aspecto
Probado fuera del juego, aún sin ver en Requiem.
- **«Cambiar ropa» en la sala:** eliges entre los trajes de Leon o de Grace que tiene tu cuenta. No desbloquea nada: si el juego no confirma que un traje es tuyo, no sale en la lista.
- **También durante la partida**, en el panel del mod (Insert), en «Ropa».
- **Tus compañeros te ven con ese traje.** Si alguno no lo tiene, te ve con la ropa normal.
- **Columna de la derecha:** al abrir los personajes o la ropa, la lista sale a la derecha y la sala sigue a la izquierda. Si no se puede, sale donde siempre.
- Al salir de la sala, el juego recupera el traje que tenías elegido en su menú.
- Puede que los nombres de los trajes no sean los del juego.
- Si el juego se cierra al poner un traje, la próxima vez sales con la ropa normal.

## Nuevo en la 1.3.1: la historia, juntos
Probado fuera del juego, aún sin ver en Requiem.
- **Las escenas ya no se saltan solas** cuando nadie lleva a su personaje. Se ven con el del juego, y se saltan votando con la V.
- **Vuestros personajes en las escenas:** si alguien lleva a Leon o a Grace, sale quien toca en la historia. Si no, sale uno de los vuestros que encaje en su cuerpo: HUNK, Zeno o un personaje importado sobre Leon, por Leon; Sherry, por Grace. Si encajan dos, el primero de la sala, igual para todos.
- Los personajes importados solo salen en el PC de quien los tenga importados.
- Puede que al hablar no se les mueva bien la boca.
- Si el juego se cierra en una escena mientras se prueba esto, la próxima vez salen como en el original.

## Nuevo en la 1.3.0: todos pueden con todo
Todo esto está probado fuera del juego, pero aún no se ha visto en Requiem.
- **Fabricar y llevar:** en la sala, cualquier personaje puede fabricar todas las recetas y llevar los objetos reservados a Leon o a Grace, también si alguien juega con Grace. Al salir de la sala vuelve a ser como en el juego original.
- **Llaves para todos** en la historia de cualquiera de los dos.
- **Mochila según el personaje:** un personaje importado puede llevar la mochila de Grace en vez del maletín. Si no le cabe todo, sigue con el maletín. En tu partida se guarda lo de Leon y lo de Grace como estaba; lo suyo va en un archivo aparte. En esa copia las armas van sin sus mejoras.
- **Fogonazo:** al disparar un compañero sale el fogonazo del juego para su arma. Si no se puede, sale la luz de antes. Hace falta que los dos tengáis la 1.3.0.
- Si el juego se cierra al probar la mochila o el fogonazo, esa parte se apaga sola la próxima vez.

## Nuevo en la 1.2.47
- **Al aparecer ya con tu personaje, el mod no le vuelve a poner las armas** que el juego ya le ha dado. Es lo último que hacía el mod antes de un cierre visto con la 1.2.45. Falta confirmar que fuera la causa.
- El registro apunta más pasos al aparecer, para encontrar antes el motivo si se vuelve a cerrar.

## Nuevo en la 1.2.46
- **La cara de los personajes importados ya se mueve:** parpadean, miran y gesticulan. No hay que elegir nada: se ha quitado la prueba de la 1.2.45.
- **Si el juego se cierra una vez al aparecer,** el personaje importado ya no pierde sus movimientos. Solo se desactivan si se cierra varias veces seguidas.
- Un posible motivo de ese cierre, corregido: el mod podía tocar un arma que el juego ya había quitado. Falta confirmarlo.
- Si el juego se cierra al aparecer, el registro de esa vez se guarda aparte, en `requiem_mp_registro_cierre.txt`.

## Nuevo en la 1.2.45
- **La cara de los personajes importados no se movía en pantalla (en pruebas):** el juego aceptaba los gestos, pero no los dibujaba. Ahora hay seis formas de hacerlo y una prueba para saber cuál funciona en tu juego: Insert > Requiem Multiplayer > «Probar la cara de...». Sale un número con cada una y eliges en cuál se ha movido.
- Si una de esas formas cierra el juego, la próxima vez no se usa.
- No hace falta volver a importar el personaje si ya lo hiciste con la 1.2.44.

## Nuevo en la 1.2.44
- **Personajes importados, la cara (en pruebas):** copian en directo las expresiones del juego: al apuntar, al golpear, al recibir un golpe, en los agarrones, al hablar y al mirar. Hace falta volver a importar el personaje; con el archivo viejo la cara queda como estaba y el mod te avisa.
- El personaje importado de un compañero pone cara de alerta con el arma en la mano.

## Nuevo en la 1.2.43
- **Sala nueva (en pruebas):** Empezar arriba, los cuatro jugadores con su personaje en el centro y las opciones abajo, separados por rayas. El cursor pasa de largo por las rayas y los nombres.
- **Submenús:** «Cambiar personaje» abre la lista con todos, y se ve quién lleva ya cada uno. «Configurar partida» solo la ve el anfitrión: el código, saltar la intro, Spacewar, echar a un jugador y cerrar la sala.
- **Empezar va directo a la partida:** salen Continuar, Cargar partida y Nueva partida, sin pasar otra vez por el menú principal. Atrás desde ahí vuelve a la sala.
- «Multijugador» ya no se cuela entre Continuar y Cargar partida.
- **«Cambiar a listo»** tiene su propia opción para todos.
- **Volver atrás ya no cierra la sala:** se cierra solo con su opción.
- La frase de abajo explica ahora cada opción, en vez de hablar siempre de la historia principal.

## Nuevo en la 1.2.42
- **Sin pantalla en negro:** el mod ya no tapa nunca la pantalla ni pone «Preparando a...». Ves y juegas desde el primer momento. La pantalla de carga del propio juego sigue igual.
- **Apareces ya con tu personaje (en pruebas):** al cargar una partida, pasar de capítulo o volver tras morir, el juego te crea directamente con el que elegiste en la sala. Si no lo acepta, sales con el de la historia y cambias a la vista. En una partida nueva sigue siendo así, si el capítulo empieza con otro.
- **Si el juego se cierra al aparecer:** la siguiente vez no se intenta en esta versión. Se vuelve a activar en el panel, en «Aparecer ya con mi personaje».
- **Personajes importados:** sus movimientos se cargan desde la sala, para no moverse como Leon los primeros segundos.

## Nuevo en la 1.2.41
- **Esquivar sin guardar la pistola (en pruebas):** el arreglo de la 1.2.39 no funcionaba. Ahora, los personajes con su propia esquiva deberían seguir con el arma en la mano. Si no sale bien, el registro dice por qué. Leon y HUNK siguen igual.

## Nuevo en la 1.2.40
- **Personajes importados:** el registro apunta también cuánto pesa cada movimiento, para arreglar antes lo que se vea raro. El juego no cambia en nada más.

## Nuevo en la 1.2.39
- **Llaves y tarjetas (en pruebas):** si al usar una la cámara se queda en el lector y la historia no sigue, el mod prueba primero con el personaje de la historia y, si no, te devuelve el control. F7 también lo intenta.
- **El Espacio solo esquiva (en pruebas):** los personajes con su propia esquiva ya no deberían guardar la pistola al esquivar.

## Nuevo en la 1.2.38
- **El Espacio solo esquiva (en pruebas):** los personajes con su propia esquiva ya no sacan el arma blanca a la vez. Leon y HUNK siguen igual.
- **Al volver de una escena o de mirar un objeto (en pruebas):** los personajes importados ya no deberían verse tumbados en el aire un instante.

## Nuevo en la 1.2.37
- **Personajes importados sobre Leon (en pruebas):** pueden llevar un cuchillo que no se gasta en vez del hacha, y no sonar con los quejidos de Leon. Al dejar el personaje todo vuelve a su sitio, y Leon y HUNK no cambian.
- **Esquiva:** solo con el Espacio y siempre con la misma espera. Quien esquiva con su propia animación ya no hace parry.

## Nuevo en la 1.2.36
- **HUNK con su propia hacha (en pruebas):** lleva la Mortal Edge del juego en vez del hacha de Leon. Si ya tenías su mochila guardada, se le cambia sola.

## Nuevo en la 1.2.35 (launcher 1.4.3)
- **Importar un personaje otra vez lo cambia de verdad:** si quedaban archivos sueltos de una versión anterior, el launcher los aparta en `requiem_mp_apartado` sin borrarlos. Antes podían ganar a los nuevos.
- **Esquivar con el botón del parry (en pruebas):** nueva forma de detectarlo, con teclado y con mando, para los personajes importados con su propia esquiva. El Espacio sigue valiendo.

## Nuevo en la 1.2.34
- **HUNK con su voz (en pruebas):** al recibir golpes, morir y atacar se oyen sus sonidos en vez de los de Leon.

## Nuevo en la 1.2.33
- **Perder el control o la cámara (en pruebas):** cambiado lo que más sospechamos que lo causaba en los personajes importados.
- Si la cámara deja de seguirte, el mod la devuelve solo a los pocos segundos.
- **F7: recuperar el control** en el momento, con cualquier personaje.

## Nuevo en la 1.2.32
- **Quitado el Hound Wolf Squad:** ya no salen Umber Eyes, Canine, Lobo, Night Howl ni Tundra.
- **Zeno sin su abrigo largo,** que se quedaba tieso al moverse. Conserva la chaqueta. Requiem no trae movimientos suyos para jugar, así que sigue andando como Leon.
- **Sherry ya no debería salir calva:** lleva otro de los peinados que trae el juego (falta verlo en Requiem).

## Nuevo en la 1.2.31 (launcher 1.4.2)
- **Esquivar ahora es con el Espacio**, no con la V, que es la tecla del mapa. El botón del parry sigue valiendo para los personajes importados con su propia esquiva.
- Con el mapa, la mochila o la pausa abiertos, no se esquiva.

## Nuevo en la 1.2.30 (launcher 1.4.1)
- **Esquiva con animación (en pruebas):** un personaje importado puede traer su propia esquiva: adelante, atrás y a los lados, con pistola o sin nada en las manos. Tu compañero también la ve.
- Esos personajes esquivan con **el mismo botón que el parry**, en teclado y en mando. Si no te responde, usa el Espacio.
- Tundra y Sherry siguen esquivando sin animación. Leon y Grace no cambian.
- Arreglado: al esquivar contra una pared ya no se sigue empujando contra ella.
- Launcher: al volver a importar un personaje se cambia entero, sin dejar restos del anterior.

## Nuevo en la 1.2.29 (launcher 1.4.0)
- **Importar personaje (en pruebas):** botón **Personajes** del launcher. Eliges el ZIP o la carpeta de un personaje que ya tengas preparado para Requiem, el launcher mira quién es y lo añade a la sala. **Quitar** borra solo lo suyo.
- Lo ves tú y quien tenga importado el suyo; los demás ven a Leon o a Grace. El mod no trae esos modelos ni los envía de un PC a otro.
- Rechaza lo que traiga programas o cambie otras partes del juego. Aun así, importa solo personajes de quien te fíes.
- **Personaje nuevo (en pruebas): Sherry**, con un modelo que ya trae Requiem. Se mueve como Grace y puede esquivar con V.
- El launcher ve las versiones nuevas en cosa de un minuto, en vez de cinco.

## Nuevo en la 1.2.28
- **Personajes nuevos (en pruebas): Zeno y el Hound Wolf Squad** (Umber Eyes, Canine, Lobo, Night Howl y Tundra). Son modelos que ya trae Requiem: no hay que crear ni descargar nada más.
- Sustituyen a Jill, Chris y Carlos, que ya no salen en la sala. No hace falta volver a crear a Jill.
- Se mueven como Leon, y Tundra como Grace. Zeno copia los gestos de la cara de Leon. En las cinemáticas siguen saliendo Leon o Grace.
- **Esquiva (en pruebas), solo para Tundra:** pulsa V para dar un paso rápido hacia donde andas, o hacia atrás si estás quieto. Durante un instante no recibes golpes. Aún no tiene animación propia ni funciona con mando.

## Nuevo en la 1.2.26
- **Jill con su propio esqueleto (en pruebas):** deja de usar el de Grace. Brazos, piernas, espalda, hombros y manos tienen las medidas de RE3, y su cuerpo es el original, sin deformar.
- Sus movimientos de RE3 ya no se adaptan al cuerpo de Grace: manos, cabeza y pies van donde los pone RE3.
- Si Requiem no admite el esqueleto nuevo, el mod coloca sus medidas hueso a hueso. En las cinemáticas sigue saliendo Grace.
- Hay que volver a crear a Jill y sus movimientos. Agacharse, apuntar, disparar, la patada, la esquiva y los agarrones siguen usando los movimientos de Grace.

## Nuevo en la 1.2.25
- **La cara de Jill en los agarrones (en pruebas):** aprieta los ojos, enseña los dientes, forcejea con la boca abierta y grita en cada mordisco. En cuanto la sueltan, se le pasa.
- Si a Jill le falta su cara, o es de una versión anterior, ahora sale un aviso abajo en la pantalla.
- Hay que volver a crear a Jill.

## Nuevo en la 1.2.24
- **Jill (en pruebas):** al empezar a caminar o correr y al parar, las piernas ya no dan un salto.
- El registro apunta qué movimientos usa el juego, para preparar la patada, la esquiva, la motosierra y los agarrones de Jill.
- Hay que volver a crear sus movimientos.

## Nuevo en la 1.2.23
- **Jill, más natural (en pruebas):** al estar quieta respira, cambia el peso, cruza los brazos y se mueve como en RE3, en vez de quedarse como una foto. También con la pistola, en tensión y malherida.
- Al girarse mueve la cabeza y los brazos como en RE3, y al parar enlaza mejor con la postura quieta.
- Hay que volver a crear sus movimientos. Agacharse, apuntar, disparar y esquivar siguen siendo los de Grace.

## Nuevo en la 1.2.22
- **La cara de Jill se mueve (en pruebas):** parpadea, mueve los ojos y gesticula con sus propios huesos de RE3. Cambia si hay enemigos cerca, si le hacen daño o si está malherida.
- Si Grace habla mientras juegas, Jill abre la boca. La Jill de un compañero parpadea y gesticula, pero no copia lo que dice.
- Hay que volver a crear a Jill para tener la cara nueva. Sin eso, o si algo falla, se queda quieta como antes. En las cinemáticas sigue saliendo Grace.

## Nuevo en la 1.2.21
- **Jill se mueve como en RE3 (en pruebas):** postura quieta, andar, correr, girarse, y lo mismo con la pistola en la mano. Cada jugador crea los movimientos desde sus propios juegos con `animar_jill.py`.
- Sin esos archivos, o si algo falla, Jill se sigue moviendo como Grace. En las cinemáticas, también.
- Agacharse, apuntar, disparar, esquivar, los agarres y las puertas siguen siendo los de Grace. La cara de Jill todavía no se mueve.

## Nuevo en la 1.2.20
- **Jill carga antes y sin cuadros:** sus archivos se piden ya en la sala, y no se la ve hasta que está lista.
- Si sus texturas no cargan, el mod lo recuerda y no repite la espera en cada capítulo.
- Si a un compañero no le carga Jill, ve a Grace en su lugar.
- Al crear a Jill: ojos, pelo, piel, cara y ropa con materiales limpios de Requiem, sin restos de Grace, y siempre con las imágenes que se ven en tu Blender. Hay que volver a crearla.

## Nuevo en la 1.2.19
- **Jill con sus propias texturas:** ahora van dentro de un paquete `.pak`, porque Requiem no carga imágenes sueltas. Hay que volver a crearla.
- Si sus texturas no cargan, Jill sale con las de Grace en vez de desaparecer.
- Quitado del panel el botón «Jill (en pruebas)».

## Nuevo en la 1.2.18
- **Jill:** de momento sale con las texturas de Grace, que son las que el juego carga. Hay que volver a crearla.
- El botón «Jill (en pruebas)» del panel mide qué texturas acepta Requiem, para poder ponerle las suyas.

## Nuevo en la 1.2.17
- **Jill, arreglo de la 1.2.16:** su modelo no llegaba a cargar y se quedaba Grace. Ahora se vuelve a poner hasta que carga, y mientras se ve a Grace.
- Si solo falla su cabeza, se ve el cuerpo de Jill con la cabeza de Grace.

## Nuevo en la 1.2.15
- **Jill ya es un personaje aparte:** si la eliges en la sala, juegas con el cuerpo, los movimientos y la mochila de Grace. Su modelo todavía no está listo, así que de momento se ve a Grace.
- **Actualizad todos:** con una versión anterior, quien elija a Jill se verá invisible.

## Nuevo en la 1.2.14
- **Prueba de Jill con un solo botón:** prueba cuatro casos seguidos, avisa en pantalla de cuál toca y lo apunta todo. Todavía no se puede jugar con Jill.

## Nuevo en la 1.2.13
- **Arreglo urgente de la 1.2.12:** faltaba cargar un archivo al empezar. Salía un error en el panel y otras partes del mod dejaban de funcionar. Actualizad todos.

## Nuevo en la 1.2.12
- **Jill, primer paso:** en el panel del mod (tecla Insert) hay una prueba para saber si Requiem acepta un modelo nuevo. Todavía no se puede jugar con Jill, y su modelo no viene con el mod.

## Nuevo en la 1.2.11
**Todavía no se ha visto dentro de Requiem. Haz antes una copia de tus partidas guardadas: esta versión cambia mochilas.**
- **HUNK tiene su propia mochila:** la primera vez en cada partida empieza con lo suyo y nada de Leon. Después conserva lo que coja y gaste.
- **La mochila de Leon no se pierde:** tu partida guardada lleva siempre la de Leon. Si dejas de ser HUNK a mitad, vuelve a cargar tu partida para recuperarla: el mod te avisa.
- **Si nadie juega con Grace:** los demás pueden coger sus cosas y usar sus llaves. Con Grace en la sala, todo sigue como antes.
- Por ahora, las mejoras de las armas de HUNK no se conservan al volver a cargar.

## Nuevo en la 1.2.10
**Todavía no se ha visto dentro de Requiem.**
- **HUNK se ve a sí mismo:** en la 1.2.9 el jugador se veía invisible en su propia pantalla.
- **El hacha se puede usar:** ahora va en su hueco, con HUNK y con Leon.
- **HUNK trae lo suyo:** Silencer 9, Clatter Carbine, hacha, munición, dos granadas y un inyector médico. Si el anfitrión es HUNK y la mochila de Leon ya tiene armas, usa esas.

## Nuevo en la 1.2.9
- **HUNK:** ya se puede elegir en la sala. Lleva el traje de The Commander, el que ya trae el juego, y los movimientos, las armas y la mochila de Leon.
- En las escenas de vídeo sale Leon. Si el traje no entra bien, te quedas con Leon entero.

## Nuevo en la 1.2.8
**Todavía no se ha visto dentro de Requiem. Haz antes una copia de tus partidas guardadas.**
- **Guardar de verdad:** el anfitrión puede guardar lleve al personaje que lleve, en sus partidas normales. Los demás siguen sin guardar: el mundo es del anfitrión.

## Nuevo en la 1.2.7
**Todavía no se ha visto dentro de Requiem.**
- **Atasco al pasar de capítulo:** si la escena que lleva al capítulo siguiente no arranca en 10 segundos, el mod pasa de capítulo él mismo.
- **Botón de emergencia para el anfitrión:** tecla Insert, «Requiem Multiplayer», «Estamos atascados», «Pasar al capítulo siguiente».

## Nuevo en la 1.2.6
- **«Dar a (nombre)»:** la fila lleva siempre el nombre del compañero, con una fila para cada uno.

## Nuevo en la 1.2.5
**Todavía no se ha visto dentro de Requiem.**
- **«Dar» en el menú del objeto** es ahora una copia de la fila «Usar», y va justo antes de «Desechar». En la 1.2.4 no llegó a salir. Si sois más de dos, sale una fila por compañero.

## Nuevo en la 1.2.4
**Todavía no se ha visto dentro de Requiem.**
- **Pasar de capítulo.** El mod ya no cambia de personaje mientras una escena está arrancando o llevándote al capítulo siguiente. Eso os dejó atascados.
- **Menos espera tras las escenas.** Vuelves a ser tu personaje en unos 2 o 3 segundos.
- **Votar para saltar una escena: tecla V.** Se salta cuando la votan todos los que la están viendo. Si solo la ves tú, basta tu voto.
- **Si nadie lleva a Grace, sus escenas se saltan solas.** Igual con las de Leon.
- **«Dar a...» en el menú del objeto.** La fila se añade ahora en el momento en que el juego dibuja ese menú. La tecla G sigue estando.
- **La criatura:** cuando se esconde en un juego, el otro ya no la saca durante un minuto. Si quien la llevaba se va a otra zona, no aparece a tu lado.
- **El mechero de Grace** también ilumina en la pantalla del compañero.

## Nuevo en la 1.2.3
- **La linterna del compañero.** Se enciende y se apaga cuando él lo hace, sale de donde la lleva, apunta hacia donde él apunta e ilumina tu mapa.

## Nuevo en la 1.2.2
- **Código fijo para las pruebas: TEST1.** Quien crea la partida tiene siempre ese código. El otro pulsa **Entrar con el código TEST1**, sin copiar nada; si la sala aún no está, la busca durante un minuto.
- Solo se entra en salas de tus **amigos de Steam**, aunque otra persona use el mismo código.
- Si no la encuentra, en el panel del mod (Insert) sale también un código como los de antes.

## Nuevo en la 1.2.1
Corregido a partir de vuestra última partida. **Todavía no se ha visto dentro de Requiem.**
- **Dar objetos, de dos formas.** En la mochila, al elegir un objeto, debe salir «Dar a...» con el nombre de cada compañero. Y con la mochila abierta, la tecla **G** abre una lista: pulsa el número de lo que quieras dar.
- **La criatura que huye de la luz** ya no debería irse y volver: solo un juego decide cuándo sale y cuándo se esconde, y en los demás se ve lo mismo.
- **Revivir:** si te atrapa y te levantan, ya no debería quedar una muerte esperando ni la mochila bloqueada.
- **Mismo capítulo:** el juego de cada uno ya no puede creer que estáis en sitios distintos con el mismo mundo. Cambiar de capítulo no manda a nadie al menú.
- **No perder lo avanzado:** cuando el juego quiere guardar y no puede porque no llevas al personaje de la historia, el mod guarda ese punto aparte. Si morís, volvéis ahí. Al abrir otro día, el anfitrión puede seguir desde él con **F8** en el menú principal. Tu partida normal no se toca.
- **Nunca sin arma:** si llegas a una zona sin ninguna, se te presta la tuya.
- **Entrar más rápido:** el mundo se prepara una sola vez.

## Nuevo en la 1.2
Escrito a partir de vuestra última partida. **Todavía no se ha visto dentro de Requiem.**
- **Siempre tu personaje.** Al entrar o cambiar de zona, la pantalla queda tapada unos segundos y sales ya con el tuyo. Los sucesos del mapa ya no te convierten en otro.
- **Escenas de vídeo:** se ven con el personaje de la historia. El cambio se hace con la pantalla tapada, y al acabar sigues con el tuyo.
- **Lo que pasa en el mapa, para todos:** si uno pone algo en marcha, como un coche que se mueve, también les pasa a los que van detrás.
- **Muertes a la vez:** el golpe que mata se ve al momento en el juego de quien lo da, y los demás se enteran enseguida, con el mismo destrozo.
- **Sales donde el juego te pone.** Solo apareces al lado del anfitrión si su partida ya estaba avanzada.
- **Menos tirones** para el anfitrión cuando alguien entra.

## Nuevo en la 1.1.1
Corregido a partir de vuestra última partida. **Todavía no se ha visto dentro de Requiem.**
- **Cierre del juego del invitado:** matar a un enemigo que había matado el compañero podía cerrar el juego. Ahora se hace en un momento seguro y, si falla, el enemigo desaparece y no se insiste.
- **Tu pausa ya no para el mundo** cuando hay alguien más: ni el menú de pausa ni la mochila. Tu personaje se queda quieto y los enemigos te pueden atacar.
- **Grace lleva la S&S M232** cargada y con 20 balas, en vez del Requiem.
- **Munición de los enemigos:** ahora sale también para Grace aunque no lleve nada parecido en la mochila.
- **Hierbas y objetos repetidos:** el mod se fija en lo que entra en tu mochila y se lo quita al compañero.
- **«Dar a...»** sale una vez por cada compañero, con su nombre. Si no aparece, también se puede dar desde el panel del mod (tecla Insert), en «Dar objetos».
- Corregido un fallo que podía quitar «Multijugador» de los menús.

## Nuevo en la 1.1
Escrito a partir de vuestras pruebas. **Todavía no se ha visto dentro de Requiem.**
- **Escenas sin salir de la partida:** antes de empezar una escena, vuelve un momento el personaje de la historia. Al acabar recuperas el tuyo. Volver a entrar queda solo como último recurso.
- **Lo que sueltan los enemigos se comparte:** sale en el mismo sitio para todos y desaparece cuando alguien lo coge.
- **Historia y mecanismos compartidos:** lo que avanza en una partida avanza en las demás: cerraduras, interruptores, contenedores, cajas fuertes y puzles.
- **Dar objetos y armas:** acércate a tu compañero, abre la mochila, elige el objeto y pulsa «Dar a...». No se dan las armas de siempre (la S&S M232 de Grace; la pistola y el hacha de Leon), ni llaves o documentos.
- **Sin vista borrosa** al jugar con otro personaje.
- Corregido un error al recibir un golpe del compañero sobre un enemigo, que pudo cerrar el juego del invitado.

## Comprobado en Requiem
- El invitado entra solo en el mundo del anfitrión y aparece a su lado.
- Los mismos enemigos para los dos, hasta diez a la vez.
- La munición de los enemigos sale para los dos.

## Nuevo en la 1.0
- **Un solo mundo, el del anfitrión.** Cuando él entra en su partida, los demás entran solos a su lado. Si carga o cambia de capítulo, le siguen.
- **Los mismos enemigos** para todos, con la misma vida. Si uno muere, muere para todos.
- **El arma del compañero en sus manos**, con sus disparos.
- **Objetos compartidos:** munición, curas y materiales son de quien los coge primero. Las llaves, armas, documentos y mejoras los coge cada uno.
- **Puertas compartidas.**
- **Caer y levantar:** con un compañero en la partida, el golpe mortal te deja en el suelo. Él se acerca, mantiene **F** y gasta una cura para levantarte. Si caéis todos, se vuelve al último punto.
- **Solo guarda el anfitrión.** El mod bloquea el guardado de los invitados mientras están en su mundo.

## Si algo falla
- Cada parte tiene su interruptor en el panel del mod («Partes de la 1.0»). Si una falla varias veces seguidas, se apaga sola y el resto sigue.
- Guarda el archivo `requiem_mp_registro.txt` de cada jugador: ahí se apunta lo que ha pasado.

## A tener en cuenta
- Los jefes, los agarres y las oleadas son lo menos seguro.
- Los cajones y las luces se comparten, pero no se ven moverse en el juego del otro.
- Un arma dada puede no funcionar con todos los personajes.
- Un jugador caído aún no tiene su propia postura.
- Si ya estás en tu propia partida, el mod no te saca de ella: pulsa **F8** para entrar en la del anfitrión.
