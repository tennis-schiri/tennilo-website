# AGENTS.md — Entwicklungsstandard 1.0

## Zusammenarbeit und Umfang
- Lies vor Änderungen die relevanten Projektdateien, aktuellen Branch und bestehenden Entscheidungen. Projektbezogene Ergänzungen unten und spezifischere AGENTS.md-Dateien gelten für ihren Bereich.
- Erfülle den Auftrag vollständig mit kleinen, überprüfbaren Änderungen. Erhalte bestehende Funktionen, Regeln, Design, Datenformate und Schnittstellen, sofern der Auftrag nichts anderes verlangt.
- Plane bei komplexen, riskanten oder mehrstufigen Aufgaben zuerst Änderungen, Risiken und Tests. Unterscheide gesicherte Fakten von Annahmen; weise auf Widersprüche hin. Frage nur bei einer echten Blockade oder einer notwendigen Entscheidung nach.
- Nutze bestehende Tools, Komponenten und Tests zuerst. Neue Abhängigkeiten, große Refactorings und Formatierungsänderungen nur bei begründetem Bedarf. Keine ungefragten Funktions-, Preis-, Marken- oder Versionsänderungen.

## Qualität und Sicherheit
- Prüfe den Diff und den aktuellen Stand vor jedem Commit bzw. PR. Bestehende fremde oder lokale Änderungen erhalten; keine unerwarteten Änderungen überschreiben.
- Führe die passenden vorhandenen Tests aus und prüfe betroffene Grenzfälle. UI: mobil/desktop bzw. native Zielgeräte, relevante Zustände, Lesbarkeit, Bedienbarkeit und reduzierte Bewegung. Reale Geräte- oder Browserprüfung ehrlich von statischen Tests unterscheiden.
- Tests mit Beispieldaten oder isolierten Testdiensten durchführen. Keine echten Buchungen, Nachrichten, Zahlungen oder produktiven Datenänderungen durch Tests auslösen.
- Keine Zugangsdaten, Tokens, private personenbezogene Daten oder Sessiondaten in Code, Git, Logs oder öffentlichen Artefakten. Nur bereits genehmigte Zugänge nutzen; Zugriffsbeschränkungen respektieren.
- Fehler untersuchen und sinnvoll beheben; nicht durch Abschalten von Tests oder Umgehen der Ursache kaschieren. Nicht ausgeführte oder fehlgeschlagene Prüfungen benennen.

## Auslieferung
- Vor einem Push Workflow-Trigger, Branch, Zielumgebung und Seiteneffekte prüfen; bei Unsicherheit einen isolierten Branch verwenden. Produktiv-Deployments, irreversible Aktionen und externe Veröffentlichungen nur entsprechend dem konkreten Auftrag; nie allein zur Demonstration auslösen.
- Nach autorisierter Veröffentlichung Ziel, Ausführungsstatus und tatsächliches Ergebnis prüfen. Ein Commit oder grüner Build ist kein Nachweis einer Live-Aktualisierung.
- Abschluss knapp berichten: Änderungen, Tests/Ergebnisse, offene Punkte und tatsächlicher Deployment-/Release-Status.

## Projektspezifische Ergänzung
### TENNILO Website
- README.md, DESIGN-GUIDE.md, BACKOFFICE.md, FOUNDERS_SETUP.md, NEWSLETTER_SETUP.md und relevante design-templates/README.md beachten. Website unter public/, DE/EN-Varianten und Produktseiten konsistent halten.
- Vorhandene Produkt-/Markenlogos, Navy/Produktakzente, Typografie, Hell/Dunkel und Designstandard bewahren. Keine erfundenen Preis-, Release-, Leistungs- oder Founders-Statusangaben; aktuelle Produktquellen überprüfen.
- Score-Kurzanleitungen in DE/EN mit tennilo-score abgleichen: identische PDFs/Prüfsummen, beide Downloadlinks. Die aktuelle Score-Version nur nach belegter Freigabe kommunizieren.
- Newsletter, Founders, Kampagnen, Backoffice und Analytics mit Testdaten prüfen; keine echten E-Mails, Zahlungen oder personenbezogenen Daten. Absender-/Einwilligungs-/Datenschutzkonfiguration nicht ungefragt ändern.
- Testbeispiele: node --test tests/score-landing-test.mjs tests/tennilo-language-test.mjs tests/tennilo-creative-test.mjs tests/tennilo-theme-test.mjs tests/founders-campaign-test.mjs; PHP-Tests und Screenshot-Voraussetzungen in backoffice-check.yml.
- deploy.yml ist manuell oder bei passenden main-Pfaden aktiv; Jobbedingungen/FTPS-Ziel prüfen. Öffentliches tennilo.de nicht mit Turnier-Test-App oder anderen Subdomains vermischen. Reine Docs-Änderungen lösen nach aktuellen Pfadfiltern keinen GitHub-Deploymentlauf aus.
