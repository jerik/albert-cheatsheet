# Title
Albert Cheatsheet angelehnt an Alfred Cheatsheet

# Idee
Einfacher Zugang zu eigenen Cheatsheets die man leicht editiere kann.

# Umsetzung 
- Codex genutzt
- Anweisung: Er arbeitet nur in diese verzeichnis und erstellt keine Dateien ausserhalb. Daher haben wir eine installscript erstellt
- gestartet mit instructions.md in repository
- über mehrere iterationen das installerscript und pluginscript erstellt
- logdateien werden in diese Verzeichnis erstellt, damit er diese direkt lesen kann
- Commando wort in albert ist zur Zeit 'cs'

# Todos
- Commando wort in plugin Seite konfigurierbar machen, default cs 
- cs edit dateiname, öffnet cheatdatei um diese direkt zu editieren. Editor konfigurierbar in plugin seite, default - default
- cs reload - um das script zu reloaded, wenn neue dateien dazugekommen sind
- in der cheatdatei können kommentare dokumentiert werden, die vom parser ignoriert werden
