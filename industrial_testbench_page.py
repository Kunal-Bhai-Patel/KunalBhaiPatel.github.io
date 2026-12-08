"""
Dedicated HTML generator for the Industrial Testbench V1.0 project detail page.
Reads verified CSV datasets and sanitised source code files from
content/projects/industrial-testbench-assets/ so the build is 100% self-contained
for GitHub Actions without relying on _reference/.
"""

import csv
import html
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DATA_DIR = BASE_DIR / "content" / "projects" / "industrial-testbench-assets"


def _load_csv_payload():
    """Parses real experimental CSVs into compact JSON arrays for interactive charts."""
    step_pts = []
    ana_path = ASSETS_DATA_DIR / "Analytical_Validation.csv"
    with open(ana_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            step_pts.append({
                "t": round(float(row["Time_s"]), 4),
                "sp": round(float(row["Setpoint_C"]), 2),
                "esp": round(float(row["ESP32_C"]), 2),
                "ref": round(float(row["Analytical_Reference_C"]), 4),
                "dev": round(float(row["Deviation_C"]), 4),
            })

    hmi_pts = []
    hmi_path = ASSETS_DATA_DIR / "HMI_Multiple_Setpoint_Test.csv"
    with open(hmi_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            valid = int(row["DataValid"])

            def _num_or_none(val):
                try:
                    v = float(val)
                    return None if v != v else round(v, 2)
                except (ValueError, TypeError):
                    return None

            hmi_pts.append({
                "t": round(float(row["Time_s"]), 3),
                "sp": _num_or_none(row["Setpoint_C"]) if valid else None,
                "pv": _num_or_none(row["Temperature_C"]) if valid else None,
                "err": _num_or_none(row["Error_C"]) if valid else None,
                "valid": valid,
                "age": round(float(row["PV_SourceAge_s"]), 2) if row["PV_SourceAge_s"] != "NaN" else 0.0,
                "st": row["ConnectionState"],
                "gw": row["GatewayCommandStatus"],
            })

    return {"step": step_pts, "hmi": hmi_pts}


def _load_sanitised_snippets():
    """Loads clean sanitised source excerpts for display inside the source-code tabs."""
    ino = (ASSETS_DATA_DIR / "Industrial_Testbench_V1.ino").read_text(encoding="utf-8")
    py_gw = (ASSETS_DATA_DIR / "Industrial_Testbench_OPCUA.py").read_text(encoding="utf-8")
    m_hmi = (ASSETS_DATA_DIR / "Industrial_Testbench_HMI.m").read_text(encoding="utf-8")
    return {
        "ino": html.escape(ino),
        "py": html.escape(py_gw),
        "matlab": html.escape("\n".join(m_hmi.splitlines()[:196]) + "\n... % [Full 271-line supervisory HMI script in prepared repository]"),
    }


def _render_table(headers, rows):
    ths = "".join([f"<th>{h}</th>" for h in headers])
    trs = []
    for row in rows:
        tds = "".join([f"<td>{cell}</td>" for cell in row])
        trs.append(f"<tr>{tds}</tr>")
    return f"""
    <div class="tb-table-wrap">
      <table class="tb-data-table">
        <thead><tr>{ths}</tr></thead>
        <tbody>{''.join(trs)}</tbody>
      </table>
    </div>
    """


def _render_cards(items, badge_prefix=""):
    out = []
    for idx, item in enumerate(items, 1):
        badge = f"{badge_prefix} {idx:02d}".strip() if badge_prefix else item.get("tag", f"{idx:02d}")
        out.append(f"""
        <article class="tb-topic-card">
          <div class="tb-topic-head">
            <span class="tb-topic-badge">{badge}</span>
            <h3 class="tb-topic-title">{item['title']}</h3>
          </div>
          <p class="tb-topic-desc">{item['desc']}</p>
        </article>
        """)
    return "\n".join(out)


def _loc(lang, en_val, de_val):
    return de_val if lang == "de" else en_val


def generate_industrial_testbench_detail(site, trans, project, lang, render_html_shell):
    """Generates the bilingual detail page for Industrial Testbench V1.0."""
    pfx = "../../../"
    is_de = lang == "de"
    p_title = project["title"][lang]
    p_sub = project["subtitle"][lang]
    p_desc = project["one_liner"][lang]
    repo_url = (project.get("repo_url") or "").strip()

    csv_payload = _load_csv_payload()
    csv_json = json.dumps(csv_payload, separators=(",", ":"))
    code_snippets = _load_sanitised_snippets()

    back_lbl = _loc(lang, "← Back to Projects", "← Zurück zur Projektübersicht")
    kicker_lbl = _loc(
        lang,
        "PERSONAL ENGINEERING PROJECT · EDUCATIONAL LABORATORY DEMONSTRATOR",
        "EIGENPROJEKT · LABOR-DEMONSTRATOR FÜR AUTOMATISIERUNGSTECHNIK",
    )
    date_badge = _loc(lang, "Commissioned · 8 December 2026", "Inbetriebnahme · 8. Dezember 2026")

    # Section jump navigation
    nav_links = [
        ("overview", _loc(lang, "Overview", "Überblick")),
        ("metrics", _loc(lang, "Metrics", "Kennwerte")),
        ("architecture", _loc(lang, "Architecture", "Architektur")),
        ("specs", _loc(lang, "Hardware & Software", "Hard- & Software")),
        ("control-math", _loc(lang, "Control Math", "Regelungstechnik")),
        ("protocols", _loc(lang, "Modbus & OPC UA", "Modbus & OPC UA")),
        ("hmi", _loc(lang, "Supervisory HMI", "HMI")),
        ("browser-sim", _loc(lang, "Browser Sim", "Browser-Sim")),
        ("experiments", _loc(lang, "Experiments", "Experimente")),
        ("commissioning", _loc(lang, "Faults & Testing", "Prüfung & Störungen")),
        ("timeline", _loc(lang, "Timeline", "Entwicklung")),
        ("gallery", _loc(lang, "Gallery", "Galerie")),
        ("documentation", _loc(lang, "Report & Code", "Bericht & Code")),
    ]
    nav_pills = "".join([f'<a class="tb-jump-pill" href="#{href}">{lbl}</a>' for href, lbl in nav_links])

    # Scope clarification banner
    scope_title = _loc(
        lang,
        "Verified Scope Distinction: Real Embedded Controller & Real Network Protocols · Simulated Thermal Plant",
        "Klare Systemabgrenzung: Reale Mikrocontroller- & Netzwerkausführung · Mathematisch simulierte Regelstrecke",
    )
    scope_text = _loc(
        lang,
        "Physical IdeaSpark ESP32-WROOM-32 hardware runs a discrete digital PI controller, Modbus TCP server (Port 502), OLED I²C telemetry, and USB-UART output over 2.4 GHz Wi-Fi. A Python gateway (asyncua + PyModbus) exposes real IEC 62541 OPC UA nodes to a MATLAB supervisory HMI. No physical heater or temperature sensor is connected: the thermal process is mathematically simulated on-chip, and Simulink serves strictly as an offline numerical reference.",
        "Auf einem physischen IdeaSpark ESP32-WROOM-32 laufen ein digitaler PI-Regler, ein Modbus-TCP-Server (Port 502), die OLED-I²C-Anzeige und die USB-UART-Diagnose über 2,4-GHz-WLAN. Ein Python-Gateway (asyncua + PyModbus) überträgt die Register als echtes OPC-UA-Informationsmodell an eine MATLAB-Bedienoberfläche. Es sind kein physischer Heizer und kein Temperatursensor angeschlossen: das thermische Verhalten wird mathematisch berechnet, Simulink dient als unabhängige Offline-Referenz.",
    )

    # Repo CTA state (strictly configurable, never fabricated)
    if repo_url:
        repo_cta_html = f'<a href="{repo_url}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">{_loc(lang, "View Prepared GitHub Repository ↗", "GitHub-Repository öffnen ↗")}</a>'
    else:
        repo_cta_html = f'<span class="btn btn-outline btn-sm btn-disabled" title="{_loc(lang, "Configurable repository link pending public release URL", "Konfigurierbarer Link bis zur Veröffentlichung hinterlegt")}">📦 {_loc(lang, "Source Package Prepared (GitHub URL Pending)", "Quellcode-Paket vorbereitet (GitHub-Link ausstehend)")}</span>'

    # Top Priority Metrics (4 Hero cards) + Secondary Metrics Table
    hero_metrics = [
        {
            "val": "0.0253 °C",
            "label": _loc(lang, "Simulink Validation RMSE", "Simulink-Validierung RMSE"),
            "sub": _loc(lang, "115 recorded ESP32 samples vs. continuous model (numerical agreement, not physical sensor accuracy)", "115 ESP32-Messpunkte vs. kontinuierliche Referenz (numerische Modellübereinstimmung)"),
        },
        {
            "val": "2",
            "label": _loc(lang, "Real Industrial Protocols", "Industrielle Protokolle"),
            "sub": _loc(lang, "Modbus TCP (Port 502) & IEC 62541 OPC UA (Port 4840) bidirectional readback", "Modbus TCP (Port 502) & IEC 62541 OPC UA (Port 4840) mit Rückleseprüfung"),
        },
        {
            "val": "0 %",
            "label": _loc(lang, "Recorded Step Overshoot", "Überschwingen (Sprungantwort)"),
            "sub": _loc(lang, "60 → 70 °C step · Rise time 24.55 s · Settling time (±0.2 °C) 40.98 s · Final error 0.0 °C", "60 → 70 °C Sprung · Anstiegszeit 24,55 s · Ausregelzeit 40,98 s · Endfehler 0,0 °C"),
        },
        {
            "val": "10 Hz · €0",
            "label": _loc(lang, "Nominal Loop · Extra Hardware Spend", "Regeltakt · Zusatzkosten"),
            "sub": _loc(lang, "Cooperative 100 ms millis() loop, 0.1 °C uint16 encoding, built with previously owned hardware", "Kooperativer 100-ms-Takt, 0,1-°C-Auflösung, aufgebaut mit vorhandener Hardware"),
        },
    ]
    hero_metrics_html = "".join([
        f"""
        <div class="tb-metric-card">
          <div class="tb-metric-val">{m['val']}</div>
          <div class="tb-metric-label">{m['label']}</div>
          <div class="tb-metric-sub">{m['sub']}</div>
        </div>
        """ for m in hero_metrics
    ])

    all_metrics_table = _render_table(
        [_loc(lang, "Engineering Metric", "Kennwert"), _loc(lang, "Recorded Value & Scope", "Messwert & Einordnung")],
        [
            [_loc(lang, "Industrial protocols implemented", "Implementierte Industrieprotokolle"), "2 (Modbus TCP & OPC UA IEC 62541)"],
            [_loc(lang, "Simulink / analytical validation RMSE", "RMSE gegen Simulink-/Analysereferenz"), "0.0253 °C (115 samples, 60 → 70 °C unsaturated step)"],
            [_loc(lang, "Mean absolute error (MAE)", "Mittlerer absoluter Fehler (MAE)"), "0.0181 °C"],
            [_loc(lang, "Maximum absolute deviation", "Maximale absolute Abweichung"), "0.0657 °C (recorded at initial sample t = 0.038 s)"],
            [_loc(lang, "Nominal embedded control frequency", "Nominaler Reglertakt"), "10 Hz (100 ms cooperative millis() interval, not hard RTOS)"],
            [_loc(lang, "Temperature encoding resolution", "Temperatur-Codierauflösung"), "0.1 °C (unsigned 16-bit integer scaled by factor 10)"],
            [_loc(lang, "Closed-loop step-response samples", "Abtastwerte der Sprungantwort"), "115 (119.32 s elapsed; non-uniform acquisition mean 1.046 s, max 4.687 s)"],
            [_loc(lang, "HMI recorded log rows", "Aufgezeichnete HMI-Datensätze"), _loc(lang, "707 rows total (704 valid, 3 invalid during fault over 719.04 s)", "707 Zeilen gesamt (704 gültig, 3 ungültig über 719,04 s)")],
            [_loc(lang, "Recorded overshoot / final steady-state error", "Überschwingen / bleibender Regelfehler"), "0 % / 0.0 °C (within 0.1 °C Modbus register quantization)"],
            [_loc(lang, "Rise time (10–90%) / Settling time (±2% step)", "Anstiegszeit (10–90 %) / Ausregelzeit (±2 %)"), "24.55 s (61→69 °C interpolated) / 40.98 s (±0.2 °C band)"],
            [_loc(lang, "Additional hardware expenditure", "Zusätzliche Hardware-Ausgaben"), _loc(lang, "€0 (constructed using previously owned hardware)", "0 € (Aufbau aus vorhandener Hardware)")],
        ],
    )

    # Hardware & Software tables (Section 9)
    hw_table = _render_table(
        [_loc(lang, "Hardware Parameter", "Hardware-Parameter"), _loc(lang, "Confirmed Specification", "Bestätigte Spezifikation")],
        [
            [_loc(lang, "Manufacturer / Board", "Hersteller / Board"), "IdeaSpark ESP32-WROOM-32 Dev Module"],
            [_loc(lang, "Microcontroller Module", "Mikrocontroller-Modul"), _loc(lang, "ESP-WROOM-32 (32-bit Xtensa LX6, dual-core up to 240 MHz)", "ESP-WROOM-32 (32-Bit Xtensa LX6, Dual-Core bis 240 MHz)")],
            [_loc(lang, "Local Display", "Lokales Display"), _loc(lang, "Integrated SSD1306-compatible OLED, 128 × 64 px", "Integriertes SSD1306-kompatibles OLED, 128 × 64 px")],
            [_loc(lang, "Display Bus & Pins", "Display-Schnittstelle & Pins"), _loc(lang, "I²C · SDA GPIO 21 · SCL GPIO 22 · Address 0x3C", "I²C · SDA GPIO 21 · SCL GPIO 22 · Adresse 0x3C")],
            [_loc(lang, "Serial Telemetry", "Serielle Schnittstelle"), _loc(lang, "USB-UART, 115200 bps (COM10 during commissioning)", "USB-UART, 115200 bps (COM10 bei Inbetriebnahme)")],
            [_loc(lang, "Wireless Connectivity", "Drahtlosnetzwerk"), "2.4 GHz Wi-Fi IEEE 802.11 b/g/n · Station (STA) · IPv4 DHCP"],
        ],
    )

    sw_list_items = [
        ("Embedded C++", _loc(lang, "Firmware Rev 0.5 on ESP32 Arduino framework (core version unlogged)", "Firmware Rev 0.5 unter ESP32 Arduino Framework (Core-Version nicht archiviert)")),
        ("Arduino IDE 2.3.11", _loc(lang, "Used for firmware compilation and serial flashing", "Kompilierung und serieller Upload der Firmware")),
        ("modbus-esp8266 v4.1.0", _loc(lang, "ESP32 Modbus TCP server library (Port 502)", "ESP32 Modbus-TCP-Serverbibliothek (Port 502)")),
        ("Adafruit GFX & SSD1306", _loc(lang, "Local OLED rendering libraries (minor versions unlogged)", "OLED-Anzeigebibliotheken (Unterversionen nicht protokolliert)")),
        ("Python · PyModbus v3.11.1 · asyncua", _loc(lang, "Asynchronous protocol gateway Rev 0.2 (Python/asyncua exact minor versions unlogged)", "Asynchrones Protokoll-Gateway Rev 0.2 (Python-/asyncua-Unterversionen nicht protokolliert)")),
        ("MATLAB R2026b · Simulink · Industrial Comm. Toolbox", _loc(lang, "Supervisory HMI Rev 1.1, OPC UA client, direct Modbus acquisition & ode4 offline reference", "Supervisory HMI Rev 1.1, OPC-UA-Client, Modbus-Erfassung & ode4 Offline-Referenz")),
        ("Visual Studio Code", _loc(lang, "Code editing, gateway inspection, and documentation workflow", "Code-Bearbeitung, Gateway-Entwicklung und Dokumentation")),
    ]
    sw_cards_html = "".join([
        f'<div class="tb-sw-item"><strong>{name}</strong><span>{desc}</span></div>' for name, desc in sw_list_items
    ])

    # Control Parameters Table (Section 10.5)
    ctrl_table = _render_table(
        [_loc(lang, "Control / Model Parameter", "Regelungs-/Modellparameter"), _loc(lang, "Implemented Value", "Implementierter Wert")],
        [
            [_loc(lang, "Proportional gain Kp / Integral gain Ki", "Proportionalbeiwert Kp / Integralbeiwert Ki"), "3.0 %/°C · 0.15 %/(°C·s)"],
            [_loc(lang, "Thermal time constant τ / Plant gain K", "Zeitkonstante τ / Streckenverstärkung K"), "20 s · 0.6 °C/%"],
            [_loc(lang, "Ambient & initial power-on temperature", "Umgebungs- & Starttemperatur nach Neustart"), "22 °C"],
            [_loc(lang, "Default setpoint on boot / Permitted range", "Standard-Sollwert nach Neustart / Zulässiger Bereich"), "40 °C · 22–75 °C"],
            [_loc(lang, "Actuator saturation & Anti-windup", "Stellgrößenbegrenzung & Anti-Windup"), _loc(lang, "0–100% clamp with conditional integration", "0–100 % Begrenzung mit bedingter Integration")],
            [_loc(lang, "Numerical integration method", "Numerisches Integrationsverfahren"), _loc(lang, "Explicit Euler using elapsed millis() dt", "Explizites Euler-Verfahren über millis()-Zeitdifferenz")],
            [_loc(lang, "Nominal controller / HMI intervals", "Nominaler Regler- / HMI-Abtasttakt"), _loc(lang, "100 ms (10 Hz) / 1 s supervisory poll", "100 ms (10 Hz) / 1 s Leitebenen-Abfrage")],
        ],
    )

    # Modbus & OPC UA tables (Section 11)
    modbus_table = _render_table(
        [
            _loc(lang, "Variable", "Variable"),
            _loc(lang, "Register Type", "Registertyp"),
            _loc(lang, "Protocol Offset", "Protokoll-Offset"),
            _loc(lang, "Conventional Addr", "Konv. Adresse"),
            _loc(lang, "MATLAB Addr", "MATLAB-Adresse"),
            _loc(lang, "Access & Scale", "Zugriff & Skalierung"),
        ],
        [
            [_loc(lang, "Temperature setpoint (SP)", "Temperatur-Sollwert (SP)"), "Holding Register", "0", "40001", "1", _loc(lang, "R/W (uint16 ×10 · e.g. 600 = 60.0 °C)", "R/W (uint16 ×10 · z. B. 600 = 60,0 °C)")],
            [_loc(lang, "Process temperature (PV)", "Prozesstemperatur (PV)"), "Input Register", "0", "30001", "1", _loc(lang, "Read-only (uint16 ×10 · e.g. 450 = 45.0 °C)", "Nur lesen (uint16 ×10 · z. B. 450 = 45,0 °C)")],
        ],
    )

    opcua_table = _render_table(
        ["NodeId (Objects/IndustrialTestbench)", _loc(lang, "Data Type", "Datentyp"), _loc(lang, "Client Access", "Client-Zugriff"), _loc(lang, "Operational Purpose", "Funktion im Informationsmodell")],
        [
            ["ThermalProcess.Setpoint", "Double", _loc(lang, "Read-only", "Nur lesen"), _loc(lang, "Confirmed ESP32 holding-register setpoint", "Bestätigter ESP32-Sollwert nach Rücklesung")],
            ["ThermalProcess.Temperature", "Double", _loc(lang, "Read-only", "Nur lesen"), _loc(lang, "Simulated process temperature", "Simulierte Prozesstemperatur")],
            ["ThermalProcess.ControlError", "Double", _loc(lang, "Read-only", "Nur lesen"), _loc(lang, "Feedback error (Setpoint − Temperature)", "Regeldifferenz (Sollwert − Istwert)")],
            ["ThermalProcess.RequestedSetpoint", "Double", _loc(lang, "Read / Write", "Lesen / Schreiben"), _loc(lang, "Supervisory command mailbox (−1 = empty sentinel)", "Kommandopuffer für Sollwertwünsche (−1 = leer)")],
            ["Diagnostics.ModbusConnected", "Boolean", _loc(lang, "Read-only", "Nur lesen"), _loc(lang, "Live Modbus poll-cycle connection status", "Status der Modbus-TCP-Verbindung")],
            ["Diagnostics.CommandStatus", "String", _loc(lang, "Read-only", "Nur lesen"), "Ready · Pending · Accepted · Rejected · Failed"],
        ],
    )

    # Interactive Browser Simulation Labels
    sim_title = _loc(lang, "Interactive Browser-Based Thermal Control Simulation", "Interaktive Browser-Simulation des Regelkreises")
    sim_banner = _loc(
        lang,
        "INTERACTIVE BROWSER SIMULATION — NOT CONNECTED TO PHYSICAL HARDWARE",
        "INTERAKTIVE BROWSER-SIMULATION — KEINE VERBINDUNG ZUR PHYSISCHEN HARDWARE",
    )
    sim_sub = _loc(
        lang,
        "Runs the exact ESP32 discrete PI controller (Kp = 3.0, Ki = 0.15, conditional-integration anti-windup, 0–100% saturation) and Euler PT1 thermal model (τ = 20 s, K = 0.6, Tamb = 22 °C) at Δt = 100 ms locally inside your browser.",
        "Berechnet im Browser exakt den digitalen PI-Regler (Kp = 3,0, Ki = 0,15, Anti-Windup, 0–100 % Stellgröße) und das Euler-PT1-Modell (τ = 20 s, K = 0,6, Tamb = 22 °C) mit Δt = 100 ms.",
    )

    # Experiments descriptions & formulas (Section 14)
    exp03_note = _loc(
        lang,
        "Recorded 15-sample normal-operation acquisition over OPC UA during a cooling transition from 70 °C to 65 °C (PV 66.4 → 65.4 °C, Error −1.4 → −0.4 °C, Connected = 1, all four OPC UA Quality IDs = 'Good'). This short capture illustrates dynamic OPC UA polling during steady operation and is not the full cooling transient or a proof of quality-code propagation during faults.",
        "Aufgezeichnete 15-Abtastwerte-Sequenz über OPC UA während einer Abkühlphase nach Sollwertwechsel 70 → 65 °C (PV 66,4 → 65,4 °C, Regelfehler −1,4 → −0,4 °C, Connected = 1, alle vier OPC-UA-Qualitätswerte 'Good'). Dies dokumentiert den dynamischen Normalbetrieb, nicht den vollständigen Abkühlvorgang oder das Störungsverhalten.",
    )

    # Commissioning Network Table & Verification Checklist (Section 15)
    icmp_table = _render_table(
        [_loc(lang, "ICMP / RF Diagnostic Parameter", "ICMP- / WLAN-Messgröße"), _loc(lang, "Observed Commissioning Result", "Beobachtetes Inbetriebnahme-Ergebnis")],
        [
            [_loc(lang, "Packets transmitted / received", "Pakete gesendet / empfangen"), _loc(lang, "4 / 4 (0% observed packet loss)", "4 / 4 (0 % beobachteter Paketverlust)")],
            [_loc(lang, "ICMP payload size", "ICMP-Paketgröße"), _loc(lang, "32 bytes", "32 Byte")],
            [_loc(lang, "Round-trip time (min / avg / max)", "Antwortzeit (Min / Mittel / Max)"), _loc(lang, "14 ms / 52 ms / 116 ms (observed: 14, 36, 45, 116 ms)", "14 ms / 52 ms / 116 ms (gemessen: 14, 36, 45, 116 ms)")],
            [_loc(lang, "Observed 2.4 GHz Wi-Fi RSSI", "Empfangsfeldstärke (2,4 GHz WLAN)"), _loc(lang, "Approximately −35 to −38 dBm", "Ca. −35 bis −38 dBm")],
        ],
    )

    verified_checks = [
        _loc(lang, "Firmware compile & flash (Arduino IDE 2.3.11)", "Firmware-Kompilierung & Upload (Arduino IDE 2.3.11)"),
        _loc(lang, "USB-UART serial diagnostics (115200 bps)", "USB-UART-Diagnoseausgabe (115200 bps)"),
        _loc(lang, "OLED I²C display (0x3C, GPIO 21/22)", "OLED I²C-Anzeige (0x3C, GPIO 21/22)"),
        _loc(lang, "2.4 GHz Wi-Fi STA connection & DHCP", "2,4-GHz-WLAN-Verbindung & DHCP"),
        _loc(lang, "ICMP ping & TCP Port 502 reachability", "ICMP-Ping & TCP Port 502 Erreichbarkeit"),
        _loc(lang, "Modbus FC03 / FC04 reads & FC06 writes + readback", "Modbus FC03 / FC04 Lesen & FC06 Schreiben + Rücklesung"),
        _loc(lang, "Embedded PI + conditional anti-windup + Euler PT1", "Digitaler PI-Regler + Anti-Windup + Euler PT1"),
        _loc(lang, "MATLAB step acquisition & CSV export (115 pts)", "MATLAB-Sprungdatenerfassung & CSV-Export (115 Proben)"),
        _loc(lang, "Simulink ode4 reference validation (RMSE 0.0253 °C)", "Simulink ode4 Validierung (RMSE 0,0253 °C)"),
        _loc(lang, "OPC UA namespace browse & dynamic reads", "OPC-UA-Namensraum & dynamische Messwertabfrage"),
        _loc(lang, "Bidirectional OPC UA command & readback confirm", "Bidirektionale OPC-UA-Sollwertübergabe & Bestätigung"),
        _loc(lang, "HMI multi-setpoint supervision (707 log rows)", "HMI-Mehrfachsollwertbetrieb (707 Log-Einträge)"),
        _loc(lang, "Modbus loss detection & invalid value blanking", "Modbus-Ausfallerkennung & Ausblendung ungültiger Werte"),
        _loc(lang, "Modbus recovery after ESP32 restart (40 °C boot)", "Modbus-Wiederherstellung nach Neustart (40 °C Standard)"),
        _loc(lang, "OPC UA server failure detection in HMI", "OPC-UA-Serverausfall-Erkennung in der HMI"),
    ]
    checks_html = "".join([f'<div class="tb-check-item tb-check-pass">✓ {c}</div>' for c in verified_checks])
    open_check_html = f'<div class="tb-check-item tb-check-open">! {_loc(lang, "Open Issue: OPC UA reconnection after restarting the Python gateway was NOT successfully demonstrated", "Offener Punkt: OPC-UA-Wiederverbindung nach Neustart des Python-Gateways nicht erfolgreich nachgewiesen")}</div>'

    # 14-Milestone Development Timeline (Section 16)
    milestones = [
        _loc(lang, "ESP32 firmware commissioning and USB-UART serial communication", "Inbetriebnahme der ESP32-Firmware und serielle USB-UART-Diagnose"),
        _loc(lang, "OLED display (SSD1306) and I²C bus integration", "Integration des OLED-Displays (SSD1306) über den I²C-Bus"),
        _loc(lang, "Wi-Fi Station mode connection and TCP/IP network commissioning", "WLAN-Station-Anbindung und TCP/IP-Netzwerk-Inbetriebnahme"),
        _loc(lang, "Modbus TCP server and register-based industrial communication", "Modbus-TCP-Server und registerbasierte Kommunikation (Port 502)"),
        _loc(lang, "Mathematical first-order thermal process simulation (Euler PT1)", "Mathematische Simulation der thermischen PT1-Regelstrecke"),
        _loc(lang, "Embedded digital PI controller and conditional-integration anti-windup", "Eingebetteter digitaler PI-Regler mit bedingtem Anti-Windup"),
        _loc(lang, "MATLAB live direct Modbus TCP data acquisition and CSV capture", "MATLAB-Direkterfassung über Modbus TCP und CSV-Export"),
        _loc(lang, "Simulink reference modelling (ode4) and quantitative error validation", "Simulink-Referenzmodellierung (ode4) und Fehleranalyse"),
        _loc(lang, "Python-based asynchronous OPC UA gateway (asyncua + PyModbus)", "Python-basiertes OPC-UA-Gateway (asyncua + PyModbus)"),
        _loc(lang, "Bidirectional OPC UA command mailbox and register readback confirmation", "Bidirektionale OPC-UA-Kommandoprüfung und Rücklesebestätigung"),
        _loc(lang, "MATLAB supervisory HMI development and timeout fix (Rev 1.1)", "Entwicklung der MATLAB Supervisory HMI inkl. Timeout-Fix (Rev 1.1)"),
        _loc(lang, "Extended multi-setpoint experiments and 707-row CSV logging", "Mehrfach-Sollwert-Versuchsreihe mit 707-Zeilen-CSV-Aufzeichnung"),
        _loc(lang, "Modbus/OPC UA communication failure and recovery testing", "Tests zu Modbus- und OPC-UA-Kommunikationsstörungen sowie Wiederanlauf"),
        _loc(lang, "Technical report authoring (8 pages) and sanitised source-code packaging", "Erstellung des technischen Projektberichts (8 Seiten) und Code-Aufbereitung"),
    ]
    timeline_html = "".join([
        f"""
        <div class="tb-timeline-item">
          <span class="tb-timeline-num">{i:02d}</span>
          <span class="tb-timeline-text">{m}</span>
        </div>
        """ for i, m in enumerate(milestones, 1)
    ])

    # Technical Topic Cards (6 cards summarizing 8 course/module principles cleanly without inventing)
    # Wait: here we summarize the 6 core engineering subsystems cleanly or rely on sections above; let's keep every section concise!

    # Gallery Images (All 10 verified assets)
    gallery_items = [
        {
            "src": f"{pfx}media/projects/industrial-testbench/physical_esp32.jpg",
            "title": _loc(lang, "01 — Physical IdeaSpark ESP32 Hardware & Workbench", "01 — Physische IdeaSpark-ESP32-Hardware am Arbeitsplatz"),
            "cap": _loc(lang, "Uncropped desk view showing the IdeaSpark ESP-WROOM-32 OLED ('TESTBENCH V1.0 | SP 40.0 C | PV 40.0 C | MODBUS ONLINE'), Hollex caliper, and macro rotary controller.", "Unbeschnittene Aufnahme des IdeaSpark ESP-WROOM-32 OLED ('TESTBENCH V1.0 | SP 40.0 C | PV 40.0 C | MODBUS ONLINE'), Hollex-Messschieber und Makro-Drehregler."),
            "wide": True,
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/hmi_operational.png",
            "title": _loc(lang, "02 — MATLAB Supervisory HMI in Normal Operation", "02 — MATLAB Supervisory HMI im Normalbetrieb"),
            "cap": _loc(lang, "Confirmed setpoint 70.0 °C, simulated PV 65.6 °C, error +4.4 °C, Modbus ONLINE, 120 s rolling trend, and gateway acknowledgement.", "Bestätigter Sollwert 70,0 °C, Prozesstemperatur 65,6 °C, Regeldifferenz +4,4 °C, Modbus ONLINE und 120-s-Trend."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/matlab_live_graph.png",
            "title": _loc(lang, "03 — Closed-Loop PI Step Response (Direct Modbus TCP)", "03 — Geschlossene PI-Sprungantwort über Modbus TCP"),
            "cap": _loc(lang, "60 → 70 °C step acquired directly from ESP32 via MATLAB (115 samples, 0% recorded overshoot, 24.55 s rise time).", "Direkte Erfassung des 60 → 70 °C Sprungs über Modbus TCP (115 Proben, 0 % Überschwingen, 24,55 s Anstiegszeit)."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/simulink_comparison.png",
            "title": _loc(lang, "04 — ESP32 vs. Continuous Simulink Validation", "04 — Vergleich ESP32 gegen Simulink-Referenzmodell"),
            "cap": _loc(lang, "Overlay of 115 ESP32 step samples against continuous ode4 Simulink response (RMSE 0.0253 °C, MAE 0.0181 °C).", "Überlagerung der 115 ESP32-Werte mit dem kontinuierlichen ode4-Simulink-Modell (RMSE 0,0253 °C, MAE 0,0181 °C)."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/simulink_model.png",
            "title": _loc(lang, "05 — Independent Simulink Reference Model", "05 — Unabhängiges Simulink-Referenzmodell"),
            "cap": _loc(lang, "Deviation-variable Simulink block diagram: Step input, PI controller C(s) = 3 + 0.15/s, PT1 plant G(s) = 0.6/(20s+1), and +60 °C offset.", "Simulink-Blockschaltbild in Abweichungsgrößen: Sollwertsprung, PI-Regler C(s) = 3 + 0,15/s, PT1-Strecke und +60 °C Arbeitspunkt."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/opcua_namespace.png",
            "title": _loc(lang, "06 — OPC UA Server Namespace Browser", "06 — OPC-UA-Namensraum im MATLAB-Browser"),
            "cap": _loc(lang, "Hierarchical Objects/IndustrialTestbench nodes inspected via MATLAB OPC UA client.", "Hierarchische Knotenstruktur unter Objects/IndustrialTestbench im MATLAB OPC-UA-Client."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/opcua_dynamic_test.png",
            "title": _loc(lang, "07 — Dynamic OPC UA Poll & Quality Output", "07 — Dynamische OPC-UA-Abfrage & Qualitätsprüfung"),
            "cap": _loc(lang, "15 cooling samples following 70 → 65 °C command showing PV 66.4 → 65.4 °C and four 'Good' OPC UA Quality IDs.", "15 Abfragezyklen beim Abkühlen nach 70 → 65 °C Kommando (PV 66,4 → 65,4 °C, vier Quality-IDs 'Good')."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/hmi_modbus_offline.png",
            "title": _loc(lang, "08 — Scenario A: Modbus Communication Fault", "08 — Szenario A: Modbus-Kommunikationsausfall"),
            "cap": _loc(lang, "OPC UA remains connected while ESP32 Modbus poll fails: process readouts suppressed (-- °C), Apply disabled, stale PV age 25.0 s.", "OPC UA bleibt verbunden, während Modbus ausfällt: Messwerte ausgeblendet (-- °C), Sollwertübernahme gesperrt."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/hmi_recovery.png",
            "title": _loc(lang, "09 — Scenario B: Modbus Communication Recovery", "09 — Szenario B: Wiederanlauf nach Modbus-Störung"),
            "cap": _loc(lang, "Discontinuous trend preserves outage gap, ESP32 boots at default 40.0 °C, and supervisory 50.0 °C command succeeds.", "Lücke im Trendverlauf dokumentiert den Ausfall; Neustart mit 40,0 °C Standard-Sollwert und erfolgreichem 50,0 °C Kommando."),
        },
        {
            "src": f"{pfx}media/projects/industrial-testbench/hmi_opcua_offline.png",
            "title": _loc(lang, "10 — Scenario C: OPC UA Server Failure", "10 — Szenario C: Ausfall des OPC-UA-Servers"),
            "cap": _loc(lang, "Python gateway stopped: HMI reports OPC UA OFFLINE, Modbus UNKNOWN, clears live readouts, and disables commands.", "Python-Gateway gestoppt: HMI meldet OPC UA OFFLINE sowie Modbus UNKNOWN und deaktiviert die Sollwertsteuerung."),
        },
    ]

    gallery_html = []
    for item in gallery_items:
        cls_extra = " tb-gallery-wide" if item.get("wide") else ""
        media_cls = "photo-card-media tb-hardware-photo-frame" if item.get("wide") else "photo-card-media contain-technical"
        gallery_html.append(f"""
        <figure class="photo-card{cls_extra}">
          <div class="{media_cls}" data-lightbox tabindex="0" role="button" aria-label="{item['title']} — Zoom">
            <img src="{item['src']}" alt="{item['title']}" loading="lazy" data-zoomable />
          </div>
          <figcaption style="padding: 0.9rem 1.1rem; display: flex; flex-direction: column; gap: 0.35rem;">
            <strong style="color: var(--text-primary); font-size: 0.94rem;">{item['title']}</strong>
            <span style="color: var(--text-secondary); font-size: 0.84rem; line-height: 1.5;">{item['cap']}</span>
          </figcaption>
        </figure>
        """)

    # Limitations & Future Developments (Section 21)
    limitations = [
        _loc(lang, "Thermal plant is mathematically simulated; digital controller runs on physical ESP32 hardware.", "Regelstrecke ist mathematisch simuliert; der Regler läuft auf realer ESP32-Hardware."),
        _loc(lang, "No physical temperature sensor or physical heating actuator is connected.", "Kein physischer Temperatursensor und kein physischer Heizaktor angeschlossen."),
        _loc(lang, "Numerical RMSE validates algorithm agreement, not physical thermal sensor accuracy.", "Der RMSE belegt rechnerische Übereinstimmung, keine reale Sensorgenauigkeit."),
        _loc(lang, "Continuous Simulink model validates only the unsaturated 60 → 70 °C operating point.", "Das Simulink-Referenzmodell prüft nur den ungesättigten 60 → 70 °C Arbeitspunkt."),
        _loc(lang, "2.4 GHz Wi-Fi communication is non-deterministic; firmware uses cooperative 100 ms millis() timing rather than hard RTOS.", "WLAN-Funkübertragung ist nicht deterministisch; die Firmware nutzt kooperatives 100-ms-Timing."),
        _loc(lang, "ICMP ping tests (4 packets, 52 ms avg) represent brief commissioning observations, not endurance stability.", "ICMP-Messwerte stammen aus einem kurzen Funktionstest und belegen keine Langzeitstabilität."),
        _loc(lang, "Localhost OPC UA uses NoSecurity; production authentication and TLS certificates are omitted.", "Lokales OPC UA läuft im Labor ohne Sicherheitszertifikate (NoSecurity)."),
        _loc(lang, "Gateway lacks queued multi-client command transactions and complete OPC UA quality propagation during Modbus errors.", "Keine transaktionale Multi-Client-Warteschlange; OPC-UA-Qualitätswerte werden bei Störungen nicht vollständig propagiert."),
        _loc(lang, "Reliable manual OPC UA reconnection after Python gateway restart remains an unresolved open issue.", "Zuverlässige manuelle OPC-UA-Wiederverbindung nach Gateway-Neustart blieb als offener Punkt unbestätigt."),
    ]
    future_items = [
        _loc(lang, "Integration of physical RTD/thermocouple temperature sensors and PWM SSR heating hardware", "Anbindung realer Temperatursensoren und eines leistungselektronischen Heizaktors (PWM/SSR)"),
        _loc(lang, "IEC 62541 OPC UA security policies, X.509 certificates, and role authentication", "Aktivierung von OPC-UA-Sicherheitszertifikaten und Benutzer-Authentifizierung"),
        _loc(lang, "Automatic HMI/gateway reconnection state machine and transactional command queues", "Automatische OPC-UA-Wiederverbindungslogik und transaktionale Kommandowarteschlangen"),
        _loc(lang, "Complete OPC UA BadCommunicationFailure StatusCode propagation to supervisory clients", "Durchgängige Weitergabe von OPC-UA-Qualitätsstatuscodes bei Modbus-Ausfällen"),
        _loc(lang, "Dedicated industrial PLC, wired Ethernet, or deterministic PROFINET/EtherCAT hardware validation", "Integration kabelgebundener Ethernet-/SPS-Technik oder deterministischer Feldbussysteme"),
        _loc(lang, "Long-duration endurance logging, automated invalid-command verification, and independent HIL rigs", "Langzeit-Stabilitätstests, automatisierte Grenzwertprüfungen und unabhängige HIL-Hardware"),
    ]
    lim_li = "".join([f"<li>{x}</li>" for x in limitations])
    fut_li = "".join([f"<li>{x}</li>" for x in future_items])

    content = f"""
    <div id="tbPageRoot">
      <div class="container" style="padding-top: 1.5rem; padding-bottom: 0.5rem;">
        <a href="{pfx}{lang}/projects/" class="back-link">{back_lbl}</a>
      </div>

      <!-- 1. HERO HEADER -->
      <header class="detail-hero" id="overview" style="padding-top: 1.25rem; padding-bottom: 2.25rem;">
        <div class="container">
          <div class="project-kicker-row">
            <span class="kicker">{kicker_lbl}</span>
            <span class="project-status-badge">{date_badge}</span>
          </div>
          <h1 class="detail-title">{p_title}</h1>
          <p class="detail-lead" style="color: var(--accent-steel); font-weight: 600; margin-bottom: 0.75rem;">{p_sub}</p>
          <p class="detail-lead" style="max-width: 860px;">{p_desc}</p>

          <div class="card-tags" style="margin-top: 1.15rem; margin-bottom: 1.35rem;">
            {"".join([f'<span class="tag-pill">{t}</span>' for t in project['tags']])}
          </div>

          <div class="tb-hero-actions">
            <a href="{pfx}{project['report_pdf']}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">
              📄 {_loc(lang, "Open Technical Report (PDF ↗)", "Technischen Bericht öffnen (PDF ↗)")}
            </a>
            <a href="{pfx}{project['report_pdf']}" download="Industrial_Testbench_Technical_Report.pdf" class="btn btn-secondary btn-sm">
              ⬇ {_loc(lang, "Download PDF (2.48 MB · 8 pp.)", "PDF herunterladen (2,48 MB · 8 S.)")}
            </a>
            <a href="#browser-sim" class="btn btn-secondary btn-sm">
              ▶ {_loc(lang, "Try Browser Control Sim ↓", "Browser-Regelsimulation starten ↓")}
            </a>
            {repo_cta_html}
          </div>

          <!-- Transparent Scope Banner -->
          <div class="tb-scope-banner">
            <strong>{scope_title}</strong>
            <p>{scope_text}</p>
          </div>

          <!-- Quick Section Anchor Bar -->
          <nav class="tb-jump-nav" aria-label="Project sections">
            {nav_pills}
          </nav>

          <!-- Hero Dual Visual Showcase: Operational HMI + Actual Uncropped ESP32 Hardware -->
          <div class="tb-hero-media-grid">
            <figure class="photo-card">
              <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="MATLAB Supervisory HMI — Zoom">
                <img src="{pfx}{project['image']}" alt="{_loc(lang, 'Operational MATLAB Supervisory HMI displaying 70.0 °C setpoint and live OPC UA trend', 'MATLAB Supervisory HMI im Betrieb mit 70,0 °C Sollwert und Live-Trend')}" loading="eager" data-zoomable />
              </div>
              <figcaption style="padding: 0.85rem 1rem;">
                <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Operational MATLAB R2026b Supervisory HMI", "MATLAB R2026b Supervisory HMI im Normalbetrieb")}</strong>
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "Confirmed 70.0 °C setpoint, 65.6 °C simulated PV, +4.4 °C error, Modbus ONLINE, 120 s live OPC UA trend.", "Bestätigter Sollwert 70,0 °C, Istwert 65,6 °C, Regelfehler +4,4 °C, Modbus ONLINE.")}</span>
              </figcaption>
            </figure>

            <figure class="photo-card">
              <div class="photo-card-media tb-hardware-photo-frame" data-lightbox tabindex="0" role="button" aria-label="Physical IdeaSpark ESP32 Hardware — Zoom">
                <img src="{pfx}{project['hardware_image']}" alt="{_loc(lang, 'Uncropped photo of physical IdeaSpark ESP-WROOM-32 OLED display showing TESTBENCH V1.0 next to Hollex caliper and macro knob keyboard', 'Unbeschnittene Aufnahme der physischen IdeaSpark ESP-WROOM-32 Hardware mit OLED-Anzeige, Hollex-Messschieber und Makro-Tastatur')}" loading="eager" data-zoomable />
              </div>
              <figcaption style="padding: 0.85rem 1rem;">
                <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Physical IdeaSpark ESP32 Hardware & Workbench", "Physische ESP32-WROOM-32 Hardware am Arbeitsplatz")}</strong>
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "OLED displaying live SP, PV, error, and Modbus ONLINE status on uncropped workbench setup (full frame preserved).", "OLED-Anzeige von Sollwert, Istwert, Fehler und Modbus-Status (unbeschnittene Originalaufnahme).")}</span>
              </figcaption>
            </figure>
          </div>
        </div>
      </header>

      <!-- 2. KEY ENGINEERING ACHIEVEMENTS -->
      <section class="section" id="metrics">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "01 / QUANTITATIVE RESULTS", "01 / QUANTITATIVE ERGEBNISSE")}</span>
            <h2>{_loc(lang, "Key Engineering Achievements", "Zentrale ingenieurtechnische Ergebnisse")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Prioritized experimental performance and validation metrics cross-checked against original CSV logs and technical documentation.", "Priorisierte Versuchs- und Validierungskennwerte auf Basis der aufgezeichneten CSV-Logs und der Projektdokumentation.")}
            </p>
          </div>

          <div class="tb-metrics-grid">
            {hero_metrics_html}
          </div>

          <details class="tb-expandable" style="margin-top: 1.5rem;">
            <summary>{_loc(lang, "View All 11 Verified Performance Metrics & Qualification Notes", "Alle 11 geprüften Leistungskennwerte & Methodenhinweise anzeigen")}</summary>
            <div class="tb-expandable-body">
              {all_metrics_table}
            </div>
          </details>
        </div>
      </section>

      <!-- 3. INTERACTIVE SYSTEM ARCHITECTURE & BIDIRECTIONAL SEQUENCE -->
      <section class="section tb-section-alt" id="architecture">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 1.75rem;">
            <span class="section-badge">{_loc(lang, "02 / SYSTEM ARCHITECTURE & PROTOCOL FLOW", "02 / SYSTEMARCHITEKTUR & KOMMUNIKATIONSFLUSS")}</span>
            <h2>{_loc(lang, "Interactive Layered Automation Architecture", "Interaktive Systemarchitektur & Protokollfluss")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Select any hardware, gateway, or validation node below to inspect its exact role, transport interface, update cadence, and engineering boundaries.", "Wählen Sie eine Systemkomponente, um Funktion, Schnittstelle, Taktrate und technische Abgrenzung einzusehen.")}
            </p>
          </div>

          <div class="tb-tab-bar" role="tablist" style="margin-bottom: 1.25rem;">
            <button type="button" class="filter-btn active" data-arch-view="topology" role="tab" aria-selected="true">{_loc(lang, "System Topology (Interactive Nodes)", "Systemtopologie (Interaktiv)")}</button>
            <button type="button" class="filter-btn" data-arch-view="sequence" role="tab" aria-selected="false">{_loc(lang, "9-Step Command & Readback Sequence", "9-Schritte-Kommando- & Rücklesesequenz")}</button>
          </div>

          <!-- View A: Interactive System Topology -->
          <div data-arch-panel="topology">
            <div class="tb-arch-layout">
              <div class="tb-arch-diagram-box">
                <div class="tb-arch-stack">
                  <button type="button" class="tb-arch-node tb-arch-node--top is-active" data-arch-node="hmi" aria-pressed="true">
                    <span class="tb-node-tag">SUPERVISORY LAYER</span>
                    <strong>MATLAB R2026b HMI (Rev 1.1)</strong>
                    <small>120 s Trend · 5 s Stale Check · CSV Export</small>
                  </button>

                  <div class="tb-arch-connector">
                    <button type="button" class="tb-arch-link-pill" data-arch-node="opcua" aria-pressed="false">
                      ↕ OPC UA · IEC 62541 · TCP Port 4840
                    </button>
                  </div>

                  <button type="button" class="tb-arch-node tb-arch-node--mid" data-arch-node="gateway" aria-pressed="false">
                    <span class="tb-node-tag">PROTOCOL CONVERTER</span>
                    <strong>Python Gateway (Rev 0.2)</strong>
                    <small>asyncua Server + PyModbus v3.11.1 · 1 s Cycle</small>
                  </button>

                  <div class="tb-arch-connector">
                    <button type="button" class="tb-arch-link-pill" data-arch-node="modbus" aria-pressed="false">
                      ↕ Modbus TCP · Port 502 · Wi-Fi STA (uint16 ×10)
                    </button>
                  </div>

                  <button type="button" class="tb-arch-node tb-arch-node--hw" data-arch-node="esp32" aria-pressed="false">
                    <span class="tb-node-tag">PHYSICAL MICROCONTROLLER</span>
                    <strong>IdeaSpark ESP32-WROOM-32 (Rev 0.5)</strong>
                    <div class="tb-hw-subgrid">
                      <span>Digital PI (100 ms / 10 Hz)</span>
                      <span>Euler PT1 Model (τ=20s)</span>
                      <span>SSD1306 OLED (I²C 0x3C)</span>
                      <span>USB-UART (115200 bps)</span>
                    </div>
                  </button>
                </div>

                <!-- Separate Offline Simulink Branch -->
                <div class="tb-arch-offline-branch">
                  <div class="tb-offline-divider">{_loc(lang, "OFFLINE VALIDATION BRANCH (SEPARATE FROM REAL-TIME LOOP)", "UNABHÄNGIGE OFFLINE-VALIDIERUNG (NICHT IM ECHTZEITKREIS)")}</div>
                  <button type="button" class="tb-arch-node tb-arch-node--offline" data-arch-node="simulink" aria-pressed="false">
                    <span class="tb-node-tag">OFFLINE NUMERICAL REFERENCE</span>
                    <strong>MATLAB / Simulink Reference (ode4 · 0.1 s)</strong>
                    <small>G(s) = 0.6/(20s+1) · C(s) = 3 + 0.15/s · RMSE 0.0253 °C (115 pts)</small>
                  </button>
                </div>
              </div>

              <div class="tb-arch-inspector-box" id="tbArchInspector" aria-live="polite">
                <!-- Populated by JS -->
              </div>
            </div>
          </div>

          <!-- View B: 9-Step Bidirectional Protocol Conversion Sequence -->
          <div data-arch-panel="sequence" style="display: none;">
            <div class="tb-sequence-grid">
              <div class="tb-seq-step"><span>01</span><div><strong>{_loc(lang, "MATLAB HMI submits request", "HMI sendet Sollwert")}</strong><p>{_loc(lang, "Writes RequestedSetpoint (22–75 °C) over OPC UA port 4840 after verifying healthy status and idle mailbox (−1).", "Schreibt RequestedSetpoint (22–75 °C) über OPC UA Port 4840 nach Prüfung des leeren Puffers (−1).")}</p></div></div>
              <div class="tb-seq-step"><span>02</span><div><strong>{_loc(lang, "Python gateway polls node", "Gateway liest Kommandoknoten")}</strong><p>{_loc(lang, "Detects RequestedSetpoint != −1.0 and immediately clears mailbox back to −1.0 sentinel.", "Erkennt RequestedSetpoint != −1,0 und setzt den Puffer auf −1,0 zurück.")}</p></div></div>
              <div class="tb-seq-step"><span>03</span><div><strong>{_loc(lang, "Range validation", "Bereichsprüfung")}</strong><p>{_loc(lang, "Verifies 22.0 <= requested <= 75.0 °C; sets CommandStatus = Pending (or Rejected if invalid).", "Prüft 22,0 <= Wert <= 75,0 °C; setzt CommandStatus = Pending (bzw. Rejected).")}</p></div></div>
              <div class="tb-seq-step"><span>04</span><div><strong>{_loc(lang, "Integer scaling (×10)", "Skalierung auf uint16 (×10)")}</strong><p>{_loc(lang, "Converts temperature to raw uint16 count (e.g. 70.0 °C → 700).", "Wandelt die Temperatur in einen skalierten Ganzzahlwert um (z. B. 70,0 °C → 700).")}</p></div></div>
              <div class="tb-seq-step"><span>05</span><div><strong>{_loc(lang, "Modbus FC06 write", "Modbus FC06 Schreibbefehl")}</strong><p>{_loc(lang, "Writes raw register value via PyModbus write_register(0, raw, unit=1) to ESP32 port 502.", "Schreibt das Holding-Register 0 über PyModbus an den ESP32 auf Port 502.")}</p></div></div>
              <div class="tb-seq-step"><span>06</span><div><strong>{_loc(lang, "Modbus FC03 readback", "Modbus FC03 Rückleseprüfung")}</strong><p>{_loc(lang, "Immediately reads Holding Register 0 back to verify check.registers[0] == raw_value; sets CommandStatus = Accepted or Failed.", "Liest Holding-Register 0 zurück, prüft Übereinstimmung und setzt CommandStatus auf Accepted oder Failed.")}</p></div></div>
              <div class="tb-seq-step"><span>07</span><div><strong>{_loc(lang, "ESP32 regulates plant", "ESP32 regelt Modellstrecke")}</strong><p>{_loc(lang, "Controller clamps setpoint, runs 100 ms digital PI loop, and updates Input Register 0 with simulated PV.", "Übernimmt Sollwert, führt den 100-ms-PI-Algorithmus aus und aktualisiert Input-Register 0.")}</p></div></div>
              <div class="tb-seq-step"><span>08</span><div><strong>{_loc(lang, "Gateway publishes OPC UA", "Gateway aktualisiert OPC UA")}</strong><p>{_loc(lang, "Reads Holding 0 + Input 0 over FC03/FC04, computes error SP − PV, and updates Setpoint, Temperature, ControlError, and ModbusConnected.", "Liest Holding 0 + Input 0, berechnet SP − PV und aktualisiert alle OPC-UA-Variablen.")}</p></div></div>
              <div class="tb-seq-step"><span>09</span><div><strong>{_loc(lang, "HMI confirms & trends", "HMI bestätigt & zeichnet auf")}</strong><p>{_loc(lang, "Verifies newer CommandStatus timestamp + matching Setpoint, updates numeric readouts, and plots rolling trend.", "Prüft neueren Status-Zeitstempel sowie Sollwert-Gleichheit und aktualisiert Anzeige und Trend.")}</p></div></div>
            </div>
          </div>
        </div>
      </section>

      <!-- 4. HARDWARE & SOFTWARE SPECIFICATIONS -->
      <section class="section" id="specs">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "03 / HARDWARE & SOFTWARE SPECIFICATIONS", "03 / HARD- UND SOFTWARE-SPEZIFIKATIONEN")}</span>
            <h2>{_loc(lang, "Embedded Hardware & Development Stack", "Eingebettete Hardware & Entwicklungsumgebung")}</h2>
          </div>

          <div class="tb-two-col">
            <div>
              <h3 class="tb-subhead">{_loc(lang, "Embedded Microcontroller & Interfaces", "Eingebetteter Mikrocontroller & Schnittstellen")}</h3>
              {hw_table}
            </div>
            <div>
              <h3 class="tb-subhead">{_loc(lang, "Software Toolchain & Confirmed Versions", "Software-Umgebung & bestätigte Versionen")}</h3>
              <div class="tb-sw-list">
                {sw_cards_html}
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 5. CONTROL ENGINEERING & MATHEMATICAL MODELLING -->
      <section class="section tb-section-alt" id="control-math">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "04 / CONTROL ENGINEERING & MODELLING", "04 / REGELUNGSTECHNIK & MATHEMATISCHE MODELLIERUNG")}</span>
            <h2>{_loc(lang, "First-Order Thermal Plant & Discrete PI Control", "PT1-Streckenmodell & digitaler PI-Regler")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Mathematical formulation and actual firmware execution order. Only Proportional and Integral actions are implemented (no derivative action).", "Mathematische Formulierung und tatsächliche Ausführungsreihenfolge der Firmware (reiner PI-Regler ohne D-Anteil).")}
            </p>
          </div>

          <div class="tb-eq-grid">
            <div class="tb-eq-card">
              <span class="tb-eq-num">10.1</span>
              <h3>{_loc(lang, "First-Order Thermal Process (PT1)", "Thermisches PT1-Verzögerungsglied")}</h3>
              <div class="tb-formula">τ · (dT / dt) = T<sub>amb</sub> + K · u − T</div>
              <div class="tb-formula tb-formula-sub">G(s) = K / (τs + 1) = 0.6 / (20s + 1)</div>
              <p>{_loc(lang, "Represents single-capacity lumped thermal inertia where plant temperature T asymptotically tracks ambient T_amb plus heating input K·u with time constant τ = 20 s.", "Einzelspeichermodell mit Zeitkonstante τ = 20 s und statischer Verstärkung K = 0,6 °C/% über der Umgebungstemperatur T_amb = 22 °C.")}</p>
            </div>

            <div class="tb-eq-card">
              <span class="tb-eq-num">10.2 &amp; 10.3</span>
              <h3>{_loc(lang, "Error & Continuous PI Controller", "Regelfehler & kontinuierlicher PI-Regler")}</h3>
              <div class="tb-formula">e(t) = T<sub>set</sub> − T<sub>process</sub></div>
              <div class="tb-formula tb-formula-sub">C(s) = K<sub>p</sub> + K<sub>i</sub> / s = 3 + 0.15 / s</div>
              <p>{_loc(lang, "Proportional gain Kp (3.0 %/°C) responds immediately to instantaneous error, while integral action Ki (0.15 %/(°C·s)) eliminates steady-state offset without derivative kick.", "P-Anteil (Kp = 3,0 %/°C) reagiert unmittelbar auf die Abweichung, während der I-Anteil (Ki = 0,15 %/(°C·s)) die bleibende Regelabweichung auf null ausregelt.")}</p>
            </div>

            <div class="tb-eq-card">
              <span class="tb-eq-num">10.4</span>
              <h3>{_loc(lang, "Explicit Euler & Conditional Anti-Windup", "Explizite Euler-Integration & Anti-Windup")}</h3>
              <div class="tb-formula">I* = I + K<sub>i</sub> · e · Δt &nbsp;|&nbsp; u = clamp(K<sub>p</sub>e + I, 0, 100)%</div>
              <div class="tb-formula tb-formula-sub">T[k+1] = T[k] + (Δt / τ) · (T<sub>amb</sub> + K · u[k] − T[k])</div>
              <p>{_loc(lang, "Uses actual elapsed millis() Δt (~100 ms). Candidate integral I* is committed only if unsaturated output is within 0–100% or if error drives saturation back inward.", "Nutzt die reale Zeitdifferenz Δt über millis(). Der Integralwert I* wird nur übernommen, wenn keine Ausgangssättigung vorliegt oder der Fehler diese abbaut.")}</p>
            </div>
          </div>

          <div class="tb-two-col" style="margin-top: 2rem; align-items: start;">
            <div>
              <h3 class="tb-subhead">{_loc(lang, "Controller & Model Parameters", "Regler- und Streckenparameter")}</h3>
              {ctrl_table}
            </div>
            <div>
              <figure class="photo-card">
                <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Simulink Reference Model Flowchart — Zoom">
                  <img src="{pfx}media/projects/industrial-testbench/simulink_model.png" alt="{_loc(lang, 'Continuous Simulink block model', 'Kontinuierliches Simulink-Referenzmodell')}" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.9rem 1rem;">
                  <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Simulink Reference Model (Unsaturated 60 → 70 °C Operating Point)", "Simulink-Referenzmodell (ungesättigter 60 → 70 °C Arbeitspunkt)")}</strong>
                  <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "Validates linear PI + PT1 response using deviation variables; omits nonlinear clamping/anti-windup exercised in wider steps.", "Validiert die lineare Sprungantwort in Abweichungsgrößen; bildet Sättigung und Anti-Windup nicht ab.")}</span>
                </figcaption>
              </figure>
            </div>
          </div>
        </div>
      </section>

      <!-- 6. INDUSTRIAL COMMUNICATION: MODBUS TCP & OPC UA -->
      <section class="section" id="protocols">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "05 / INDUSTRIAL COMMUNICATION", "05 / INDUSTRIELLE KOMMUNIKATION")}</span>
            <h2>Modbus TCP &amp; OPC UA (IEC 62541)</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Two complementary industrial communication layers bridging microcontroller register memory to object-oriented supervisory monitoring.", "Zwei aufeinander abgestimmte Industrieprotokolle zwischen binärem Controller-Registerspeicher und objektbasiertem Informationsmodell.")}
            </p>
          </div>

          <div class="tb-proto-block">
            <h3 class="tb-subhead">11.1 Modbus TCP — {_loc(lang, "Register Mapping & Fixed-Point Scaling", "Registerbelegung & Festkomma-Skalierung")}</h3>
            <p style="color: var(--text-secondary); line-height: 1.7; margin-bottom: 1rem;">
              {_loc(
                lang,
                "The ESP32 hosts a Modbus TCP server on Port 502 (IPv4 over Wi-Fi STA). All temperatures are exchanged as unsigned 16-bit integers (uint16) scaled by factor 10 (0.1 °C encoding resolution: 400 = 40.0 °C, 450 = 45.0 °C, 600 = 60.0 °C). Confirmed function codes are FC03 (Read Holding Registers), FC04 (Read Input Registers), and FC06 (Write Single Register via PyModbus). Note that Modbus wire offsets are zero-based (0), conventional documentation maps them to 40001/30001, and MATLAB direct Modbus calls use one-based index 1.",
                "Der ESP32 arbeitet als Modbus-TCP-Server auf Port 502. Temperaturen werden als vorzeichenlose 16-Bit-Ganzzahlen (uint16) mit Faktor 10 übertragen (Auflösung 0,1 °C: 400 = 40,0 °C, 450 = 45,0 °C, 600 = 60,0 °C). Bestätigte Funktionscodes sind FC03, FC04 sowie FC06 über das Python-Gateway. Zu beachten sind nullbasierte Protokoll-Offsets (0), konventionelle Adressen (40001/30001) und einbasierte MATLAB-Indizes (1)."
              )}
            </p>
            {modbus_table}
          </div>

          <div class="tb-proto-block" style="margin-top: 2.5rem;">
            <h3 class="tb-subhead">11.2 OPC UA — {_loc(lang, "IEC 62541 Information Model & Command State Machine", "IEC-62541-Informationsmodell & Kommando-Zustandsautomat")}</h3>
            <p style="color: var(--text-secondary); line-height: 1.7; margin-bottom: 1.25rem;">
              {_loc(
                lang,
                "The Python gateway serves namespace urn:industrial:testbench:v1 on opc.tcp://127.0.0.1:4840/IndustrialTestbench (NoSecurity local lab policy, polling ESP32 every 1 s). RequestedSetpoint acts purely as a writable command mailbox (−1 idle sentinel) distinct from Setpoint, which reflects confirmed ESP32 register state after FC03 readback. Note: PROFINET, EtherCAT, PROFIBUS, Siemens TIA Portal, and PLC hardware were not implemented in this project.",
                "Das Python-Gateway stellt den Namensraum urn:industrial:testbench:v1 unter opc.tcp://127.0.0.1:4840/IndustrialTestbench (NoSecurity für Laborbetrieb, 1-s-Abtastzyklus) bereit. RequestedSetpoint dient als reiner Kommandopuffer (−1 = Leerzustand), strikt getrennt von Setpoint als rückgelesenem Controller-Sollwert. Hinweis: PROFINET, EtherCAT, PROFIBUS, TIA Portal oder eine SPS wurden hier nicht eingesetzt."
              )}
            </p>

            <div class="tb-two-col" style="margin-bottom: 1.5rem;">
              <div class="tb-code-tree">
                <div class="tb-code-tree-label">OPC UA Hierarchy · Namespace Index 2</div>
                <pre>IndustrialTestbench
├── ThermalProcess
│   ├── Setpoint          (Double, Read-Only)
│   ├── Temperature       (Double, Read-Only)
│   ├── ControlError      (Double, Read-Only)
│   └── RequestedSetpoint (Double, R/W · -1 sentinel)
└── Diagnostics
    ├── ModbusConnected   (Boolean, Read-Only)
    └── CommandStatus     (String, Read-Only)</pre>
              </div>
              <div class="tb-states-box">
                <strong style="display:block; margin-bottom:0.6rem; color: var(--text-primary);">{_loc(lang, "Gateway CommandStatus States", "Gateway-Kommandostatus (CommandStatus)")}</strong>
                <ul>
                  <li><code>Ready</code> — {_loc(lang, "Initial state waiting for command", "Startzustand, bereit für Sollwertkommandos")}</li>
                  <li><code>Pending</code> — {_loc(lang, "Validated 22–75 °C write in progress", "Validierter Schreibvorgang (22–75 °C) aktiv")}</li>
                  <li><code>Accepted</code> — {_loc(lang, "FC06 write confirmed by FC03 register readback", "FC06-Schreiben durch FC03-Rücklesung bestätigt")}</li>
                  <li><code>Rejected</code> — {_loc(lang, "Out-of-range setpoint refused", "Ungültiger Sollwert außerhalb 22–75 °C verworfen")}</li>
                  <li><code>Failed</code> — {_loc(lang, "Modbus write or readback mismatch error", "Schreib- oder Rücklesefehler gemeldet")}</li>
                </ul>
              </div>
            </div>

            {opcua_table}

            <div class="tb-two-col" style="margin-top: 1.5rem;">
              <figure class="photo-card">
                <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="OPC UA Namespace Browser — Zoom">
                  <img src="{pfx}media/projects/industrial-testbench/opcua_namespace.png" alt="OPC UA namespace browse view" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.8rem 1rem;">
                  <strong style="color: var(--text-primary); font-size: 0.88rem;">OPC UA Namespace Browser</strong>
                  <span style="display: block; font-size: 0.8rem; color: var(--text-secondary);">{_loc(lang, "Browsed ThermalProcess and Diagnostics nodes from MATLAB client.", "Ausgelesene Knoten unter IndustrialTestbench im MATLAB-Client.")}</span>
                </figcaption>
              </figure>
              <figure class="photo-card">
                <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Dynamic OPC UA Test — Zoom">
                  <img src="{pfx}media/projects/industrial-testbench/opcua_dynamic_test.png" alt="Dynamic OPC UA cooling test command output" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.8rem 1rem;">
                  <strong style="color: var(--text-primary); font-size: 0.88rem;">{_loc(lang, "Experiment 03 — Dynamic OPC UA Poll (15 Samples)", "Experiment 03 — Dynamische OPC-UA-Abfrage (15 Proben)")}</strong>
                  <span style="display: block; font-size: 0.8rem; color: var(--text-secondary);">{exp03_note}</span>
                </figcaption>
              </figure>
            </div>
          </div>
        </div>
      </section>

      <!-- 7. SUPERVISORY HMI -->
      <section class="section tb-section-alt" id="hmi">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "06 / SUPERVISORY HMI", "06 / ÜBERGEORDNETE BEDIENOBERFLÄCHE")}</span>
            <h2>{_loc(lang, "MATLAB Supervisory HMI (Revision 1.1)", "MATLAB Supervisory HMI (Revision 1.1)")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Communicates strictly via OPC UA (port 4840), enforcing source-age freshness checks, invalid-data blanking, readback verification, and CSV export.", "Kommuniziert ausschließlich über OPC UA (Port 4840) und integriert Aktualitätsprüfung, Störungsausblendung, Rücklesebestätigung und CSV-Export.")}
            </p>
          </div>

          <div class="tb-two-col" style="align-items: center;">
            <figure class="photo-card">
              <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Supervisory HMI Operational View — Zoom">
                <img src="{pfx}media/projects/industrial-testbench/hmi_operational.png" alt="Supervisory HMI screenshot" loading="lazy" data-zoomable />
              </div>
              <figcaption style="padding: 0.85rem 1rem;">
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "Operational MATLAB UI capturing setpoint transitions and live readback acknowledgement.", "MATLAB-Oberfläche während aktiver Sollwertsprünge und Rücklesebestätigung.")}</span>
              </figcaption>
            </figure>

            <div class="tb-hmi-specs-box">
              <ul class="tb-clean-list">
                <li><strong>{_loc(lang, "Acquisition & Window:", "Abtastung & Fenster:")}</strong> 1 s fixed-spacing timer · 120 s rolling trend</li>
                <li><strong>{_loc(lang, "Freshness & Fault Suppression:", "Aktualitätsprüfung:")}</strong> 5 s PV age limit · blanks <code>-- °C</code> and breaks trend when stale or offline</li>
                <li><strong>{_loc(lang, "Command Confirmation:", "Kommandobestätigung:")}</strong> 12 s timeout waiting for newer <code>CommandStatus</code> timestamp &amp; matching SP</li>
                <li><strong>{_loc(lang, "Input Limits & Export:", "Eingabegrenzen & Export:")}</strong> 22.0–75.0 °C (0.1 °C step) · one-click <code>Export CSV</code> table output</li>
                <li><strong>{_loc(lang, "Version 1.1 Fix:", "Fehlerbehebung V1.1:")}</strong> {_loc(lang, "Resolved read-only MATLAB OPC UA Timeout property that blocked initial connections.", "Korrektur einer schreibgeschützten MATLAB-OPC-UA-Timeout-Zuweisung.")}</li>
              </ul>
              <div class="tb-warn-box" style="margin-top: 1rem;">
                <strong>{_loc(lang, "Known Recovery Limitation:", "Bekannte Einschränkung:")}</strong>
                {_loc(lang, "While a manual 'Reconnect OPC UA' button exists in UI, reliable reconnection after restarting the Python OPC UA gateway was not successfully demonstrated.", "Ein manueller 'Reconnect OPC UA'-Button ist vorhanden, eine zuverlässige Wiederverbindung nach Gateway-Neustart konnte jedoch nicht bestätigt werden.")}
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 8. INTERACTIVE BROWSER ENGINEERING SIMULATION -->
      <section class="section" id="browser-sim">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 860px; margin-bottom: 1.5rem;">
            <span class="section-badge">{_loc(lang, "07 / INTERACTIVE ENGINEERING DEMONSTRATOR", "07 / INTERAKTIVE BROWSER-DEMONSTRATION")}</span>
            <h2>{sim_title}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 820px;">{sim_sub}</p>
          </div>

          <div class="tb-sim-banner">
            <span>⚠</span> <strong>{sim_banner}</strong>
          </div>

          <div class="tb-sim-dashboard">
            <div class="tb-sim-topbar">
              <span id="simStatusBadge" class="tb-sim-status is-online">SIMULATION RUNNING</span>
              <span id="simElapsedTime" class="tb-sim-time">t = 0.0 s</span>
            </div>

            <div class="tb-sim-readouts">
              <div class="tb-sim-cell"><span>{_loc(lang, "CONFIRMED SP", "BESTÄTIGTER SP")}</span><strong id="simValSp">40.0 °C</strong></div>
              <div class="tb-sim-cell"><span>{_loc(lang, "REQUESTED SP", "GEWÜNSCHTER SP")}</span><strong id="simValReq">50.0 °C</strong></div>
              <div class="tb-sim-cell"><span>{_loc(lang, "SIMULATED PV", "SIMULIERTE PV")}</span><strong id="simValPv">22.0 °C</strong></div>
              <div class="tb-sim-cell"><span>{_loc(lang, "CONTROL ERROR", "REGELFEHLER")}</span><strong id="simValErr">+18.0 °C</strong></div>
              <div class="tb-sim-cell"><span>{_loc(lang, "HEATER POWER u", "HEIZLEISTUNG u")}</span><strong id="simValHeater">0.0 %</strong></div>
              <div class="tb-sim-cell"><span>{_loc(lang, "MODBUS REGISTERS", "MODBUS-REGISTER")}</span><strong id="simValReg" style="font-size:0.88rem;">Hreg[0]=400 · Ireg[0]=220</strong></div>
            </div>

            <div class="tb-sim-canvas-wrap">
              <canvas id="tbSimCanvas" aria-label="{sim_title}"></canvas>
            </div>
            <div class="tb-sim-legend">
              <span><i style="background:#f59e0b"></i> {_loc(lang, "Setpoint (dashed, °C)", "Sollwert (gestrichelt, °C)")}</span>
              <span><i style="background:#3b82f6"></i> {_loc(lang, "Simulated Temp (°C)", "Prozesstemperatur (°C)")}</span>
              <span><i style="background:#10b981"></i> {_loc(lang, "Heater Output (0–100%)", "Heizleistung (0–100 %)")}</span>
            </div>

            <div class="tb-sim-controls">
              <div class="tb-sim-ctrl-group">
                <label for="simSpInput">{_loc(lang, "Setpoint (22–75 °C):", "Sollwert (22–75 °C):")}</label>
                <div style="display: flex; align-items: center; gap: 0.65rem; flex-wrap: wrap;">
                  <input type="range" id="simSpInput" min="22" max="75" step="0.5" value="50" />
                  <input type="number" id="simSpNum" min="22" max="75" step="0.5" value="50.0" class="tb-num-input" aria-label="Numeric setpoint" />
                  <button type="button" id="simApplyBtn" class="btn btn-primary btn-sm">{_loc(lang, "Apply Setpoint", "Übernehmen")}</button>
                </div>
              </div>

              <div class="tb-sim-ctrl-group">
                <span class="tb-ctrl-lbl">{_loc(lang, "Quick Steps & Fault Injection:", "Schnellwahl & Störungstests:")}</span>
                <div class="tb-sim-btn-row">
                  <button type="button" class="filter-btn" data-sim-preset="step60to70">60 → 70 °C {_loc(lang, "Ref Step", "Ref.-Sprung")}</button>
                  <button type="button" class="filter-btn" data-sim-preset="75">75 °C Max</button>
                  <button type="button" class="filter-btn" data-sim-preset="22">22 °C {_loc(lang, "Cooling", "Abkühlen")}</button>
                  <button type="button" id="simFaultBtn" class="filter-btn">{_loc(lang, "Simulate Modbus Fault", "Modbus-Störung simulieren")}</button>
                  <button type="button" id="simRebootBtn" class="filter-btn">{_loc(lang, "Simulate ESP32 Restart", "ESP32-Neustart (40/22 °C)")}</button>
                </div>
              </div>

              <div class="tb-sim-ctrl-group">
                <span class="tb-ctrl-lbl">{_loc(lang, "Execution & Time Scale:", "Steuerung & Geschwindigkeit:")}</span>
                <div class="tb-sim-btn-row">
                  <button type="button" id="simPauseBtn" class="filter-btn">{_loc(lang, "Pause", "Pausieren")}</button>
                  <button type="button" id="simResetBtn" class="filter-btn">{_loc(lang, "Reset", "Zurücksetzen")}</button>
                  <select id="simSpeedSelect" class="tb-select-input" aria-label="{_loc(lang, 'Simulation speed', 'Simulationsgeschwindigkeit')}">
                    <option value="1">1× {_loc(lang, "Real Time", "Echtzeit")}</option>
                    <option value="2" selected>2× {_loc(lang, "Speed", "Tempo")}</option>
                    <option value="5">5× {_loc(lang, "Fast", "Schnell")}</option>
                    <option value="10">10× {_loc(lang, "Rapid", "Zeitraffer")}</option>
                  </select>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 9. EXPERIMENTAL RESULTS & INTERACTIVE CSV CHARTS -->
      <section class="section tb-section-alt" id="experiments">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 840px; margin-bottom: 1.75rem;">
            <span class="section-badge">{_loc(lang, "08 / EXPERIMENTAL VALIDATION (REAL CSV DATA)", "08 / EXPERIMENTELLE VALIDIERUNG (ECHTE CSV-DATEN)")}</span>
            <h2>{_loc(lang, "Interactive Recorded Curves & Numerical Validation", "Interaktive Versuchsdaten & numerische Validierung")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 820px;">
              {_loc(lang, "Plotted directly from original unmodified Thermal_Step_Response.csv (115 rows), Analytical_Validation.csv, and HMI_Multiple_Setpoint_Test.csv (707 rows). Curves break explicitly across invalid readings (rows 118–120) without interpolation.", "Direkt aus den unveränderten Messdateien Thermal_Step_Response.csv (115 Proben), Analytical_Validation.csv und HMI_Multiple_Setpoint_Test.csv (707 Zeilen) gezeichnet – ungültige Messlücken werden exakt unterbrochen dargestellt.")}
            </p>
          </div>

          <div class="tb-exp-box" id="tbExpExplorerBox">
            <div class="tb-exp-toolbar">
              <div class="tb-tab-bar" role="tablist">
                <button type="button" class="filter-btn active" data-exp-tab="step" role="tab" aria-selected="true">{_loc(lang, "Exp 01 & 02: 60 → 70 °C Step + Simulink Ref (115 pts)", "Exp 01 & 02: 60 → 70 °C Sprung + Simulink-Ref. (115 Pkt.)")}</button>
                <button type="button" class="filter-btn" data-exp-tab="hmi" role="tab" aria-selected="false">{_loc(lang, "Exp 04: Extended HMI Multi-Setpoint Log (707 rows)", "Exp 04: Mehrfach-Sollwert-Protokoll (707 Zeilen)")}</button>
              </div>
              <div class="tb-exp-actions">
                <label id="tbExpDevToggleWrap" class="tb-chk-label">
                  <input type="checkbox" id="tbExpShowDev" /> {_loc(lang, "Show Deviation Curve", "Abweichung einblenden")}
                </label>
                <button type="button" id="tbExpFullscreenBtn" class="filter-btn">{_loc(lang, "Enlarge Chart ⤢", "Vollbild-Diagramm ⤢")}</button>
              </div>
            </div>

            <div class="tb-exp-zoom-row" id="tbExpZoomBar"></div>

            <div class="tb-exp-canvas-wrap">
              <canvas id="tbExpCanvas" aria-label="{_loc(lang, 'Interactive experimental telemetry chart', 'Interaktives Versuchsdaten-Diagramm')}"></canvas>
              <div id="tbExpTooltip" class="tb-exp-tooltip" style="display: none;"></div>
            </div>

            <div class="tb-sim-legend" id="tbExpLegend" style="margin-top: 0.75rem;"></div>
          </div>

          <!-- Analytical Error Formula & Supporting Plots -->
          <div class="tb-two-col" style="margin-top: 2rem;">
            <div class="tb-eq-card">
              <span class="tb-eq-num">{_loc(lang, "VALIDATION METHODOLOGY", "VALIDIERUNGSMETHODIK")}</span>
              <h3>{_loc(lang, "60 → 70 °C Operating-Point Error Metrics", "Fehlerrechnung am 60 → 70 °C Arbeitspunkt")}</h3>
              <div class="tb-formula">T<sub>ref</sub>(t) = 70 − 10 · exp(−0.09 · t)</div>
              <div class="tb-formula tb-formula-sub">RMSE = √(mean(Δ²)) = 0.0253 °C &nbsp;|&nbsp; MAE = mean(|Δ|) = 0.0181 °C</div>
              <p>{_loc(lang, "Generated continuous reference response aligns with the 115 actual acquisition timestamps between 0.038 s and 119.32 s. Max absolute deviation is 0.0657 °C at startup due to finite 0.1 °C quantization and cooperative timing.", "Die kontinuierliche Referenzkurve T(t) wird mit den 115 realen Zeitstempeln verglichen. Die maximale Abweichung beträgt 0,0657 °C infolge von 0,1-°C-Quantisierung und kooperativem Timing.")}</p>
            </div>

            <div class="tb-two-col" style="gap: 1rem;">
              <figure class="photo-card">
                <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Original MATLAB Plot — Zoom">
                  <img src="{pfx}media/projects/industrial-testbench/matlab_live_graph.png" alt="Original MATLAB direct step response plot" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.65rem 0.85rem; font-size: 0.8rem;">{_loc(lang, "Original MATLAB Live Step Capture", "Originale MATLAB-Sprungerfassung")}</figcaption>
              </figure>
              <figure class="photo-card">
                <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Original Simulink Comparison Plot — Zoom">
                  <img src="{pfx}media/projects/industrial-testbench/simulink_comparison.png" alt="Original ESP32 vs Simulink plot" loading="lazy" data-zoomable />
                </div>
                <figcaption style="padding: 0.65rem 0.85rem; font-size: 0.8rem;">{_loc(lang, "Original Simulink Overlay Export", "Originaler Simulink-Vergleichsexport")}</figcaption>
              </figure>
            </div>
          </div>
        </div>
      </section>

      <!-- 10. COMMISSIONING, NETWORK DIAGNOSTICS & FAULT SCENARIOS -->
      <section class="section" id="commissioning">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "09 / COMMISSIONING & FAULT SCENARIOS", "09 / INBETRIEBNAHME & STÖRUNGSSZENARIEN")}</span>
            <h2>{_loc(lang, "Network Diagnostics, Verification & Fault Handling", "Netzwerkdiagnose, Verifikation & Fehlerverhalten")}</h2>
          </div>

          <div class="tb-two-col" style="margin-bottom: 2.25rem; align-items: start;">
            <div>
              <h3 class="tb-subhead">{_loc(lang, "ICMP Commissioning Results (Limited Observation)", "ICMP-Netzwerktest (begrenzte Stichprobe)")}</h3>
              {icmp_table}
            </div>
            <div>
              <h3 class="tb-subhead">{_loc(lang, "Verification Record", "Verifikationsstatus")}</h3>
              <div class="tb-checklist-grid">
                {checks_html}
                {open_check_html}
              </div>
            </div>
          </div>

          <h3 class="tb-subhead" style="margin-bottom: 1.25rem;">{_loc(lang, "Recorded Communication Failure & Recovery Scenarios", "Dokumentierte Kommunikationsstörungen & Wiederanlauf")}</h3>
          <div class="tb-faults-grid">
            <figure class="photo-card">
              <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Scenario A Modbus Fault — Zoom">
                <img src="{pfx}media/projects/industrial-testbench/hmi_modbus_offline.png" alt="HMI Modbus offline state" loading="lazy" data-zoomable />
              </div>
              <figcaption style="padding: 0.9rem 1rem;">
                <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Scenario A — ESP32 / Modbus Failure", "Szenario A — Modbus-Ausfall am ESP32")}</strong>
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "OPC UA stays connected while gateway reports Modbus offline; stale readings blanked (-- °C), Apply disabled, trend breaks cleanly.", "OPC UA bleibt verbunden, Modbus fällt aus: Anzeigewerte ausgeblendet (-- °C), Steuerung gesperrt.")}</span>
              </figcaption>
            </figure>

            <figure class="photo-card">
              <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Scenario B Modbus Recovery — Zoom">
                <img src="{pfx}media/projects/industrial-testbench/hmi_recovery.png" alt="HMI Modbus recovery state" loading="lazy" data-zoomable />
              </div>
              <figcaption style="padding: 0.9rem 1rem;">
                <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Scenario B — Modbus Recovery after Reboot", "Szenario B — Wiederanlauf nach ESP32-Neustart")}</strong>
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "Outage gap preserved on trend; controller reboots cleanly to default 40.0 °C SP before accepting 50.0 °C command.", "Ausfalllücke im Trend sichtbar; Neustart bei Standard-Sollwert 40,0 °C, danach 50,0 °C bestätigt.")}</span>
              </figcaption>
            </figure>

            <figure class="photo-card">
              <div class="photo-card-media contain-technical" data-lightbox tabindex="0" role="button" aria-label="Scenario C OPC UA Failure — Zoom">
                <img src="{pfx}media/projects/industrial-testbench/hmi_opcua_offline.png" alt="HMI OPC UA offline state" loading="lazy" data-zoomable />
              </div>
              <figcaption style="padding: 0.9rem 1rem;">
                <strong style="color: var(--text-primary); display: block; font-size: 0.9rem;">{_loc(lang, "Scenario C — OPC UA Server Failure", "Szenario C — Ausfall des OPC-UA-Servers")}</strong>
                <span style="font-size: 0.82rem; color: var(--text-secondary);">{_loc(lang, "Gateway unreachable: HMI displays OPC UA OFFLINE / Modbus UNKNOWN and locks controls (manual reconnect after restart unresolved).", "Gateway nicht erreichbar: OPC UA OFFLINE, Steuerung gesperrt (Wiederverbindung nach Neustart offen).")}</span>
              </figcaption>
            </figure>
          </div>
        </div>
      </section>

      <!-- 11. ITERATIVE DEVELOPMENT TIMELINE -->
      <section class="section tb-section-alt" id="timeline">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 1.75rem;">
            <span class="section-badge">{_loc(lang, "10 / DEVELOPMENT TIMELINE · 7–8 DECEMBER 2026", "10 / ENTWICKLUNGSVERLAUF · 7.–8. DEZEMBER 2026")}</span>
            <h2>{_loc(lang, "Iterative Engineering & Commissioning Milestones", "Iterative Entwicklungs- und Inbetriebnahmeschritte")}</h2>
          </div>

          <div class="tb-timeline-grid">
            {timeline_html}
          </div>
        </div>
      </section>

      <!-- 12. COMPLETE SCREENSHOT GALLERY -->
      <section class="section" id="gallery">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 1.75rem;">
            <span class="section-badge">{_loc(lang, "11 / HARDWARE & SOFTWARE EVIDENCE GALLERY", "11 / BILD- & VERSUCHSGALERIE")}</span>
            <h2>{_loc(lang, "Commissioning Screenshots & Hardware Documentation", "Hardware-Aufnahme & Versuchs-Screenshots")}</h2>
            <p class="section-desc" style="margin-left: 0; max-width: 780px;">
              {_loc(lang, "Click or press Enter on any image to inspect full resolution.", "Klicken Sie auf ein Bild oder bestätigen Sie mit Enter zur Vollansicht.")}
            </p>
          </div>

          <div class="tb-gallery-grid">
            {"".join(gallery_html)}
          </div>
        </div>
      </section>

      <!-- 13. DOWNLOADABLE REPORT, SOURCE PACKAGE & LIMITATIONS -->
      <section class="section tb-section-alt" id="documentation">
        <div class="container">
          <div class="section-header" style="text-align: left; max-width: 820px; margin-bottom: 2rem;">
            <span class="section-badge">{_loc(lang, "12 / DOCUMENTATION, SOURCE CODE & LIMITATIONS", "12 / BERICHT, QUELLCODE & GRENZEN")}</span>
            <h2>{_loc(lang, "Technical Project Report & Repository Modules", "Technischer Projektbericht & Quellcode-Module")}</h2>
          </div>

          <!-- Technical Report PDF Download Card -->
          <div class="tb-report-card">
            <div>
              <span class="kicker">PDF · 8 {_loc(lang, "PAGES", "SEITEN")} · 2.48 MB (2,596,648 {_loc(lang, "BYTES", "BYTES")})</span>
              <h3 style="margin: 0.4rem 0 0.6rem; font-size: 1.3rem;">Industrial Testbench V1.0 — {_loc(lang, "Technical Project Report", "Technischer Projektbericht")}</h3>
              <p style="margin: 0; color: var(--text-secondary); line-height: 1.6; max-width: 720px; font-size: 0.94rem;">
                {_loc(lang, "Complete 8-page technical engineering report covering system architecture, hardware specifications, control equations, Modbus TCP & OPC UA interfaces, Simulink numerical validation, experimental results, commissioning, and known limitations.", "Vollständiger 8-seitiger Projektbericht mit Systemarchitektur, Hardware-Spezifikationen, Regelungsgleichungen, Modbus-TCP- & OPC-UA-Schnittstellen, Simulink-Validierung, Versuchsergebnissen, Inbetriebnahme und technischen Grenzen.")}
              </p>
            </div>
            <div class="tb-report-actions">
              <a href="{pfx}{project['report_pdf']}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">
                📄 {_loc(lang, "Open PDF ↗", "PDF öffnen ↗")}
              </a>
              <a href="{pfx}{project['report_pdf']}" download="Industrial_Testbench_Technical_Report.pdf" class="btn btn-secondary btn-sm">
                ⬇ {_loc(lang, "Download PDF", "PDF herunterladen")}
              </a>
            </div>
          </div>

          <!-- Prepared Source Code Package -->
          <div style="margin-top: 2.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 1rem; margin-bottom: 1rem;">
              <h3 class="tb-subhead" style="margin: 0;">{_loc(lang, "Sanitised Source-Code Preview", "Bereinigte Quellcode-Einblicke")}</h3>
              {repo_cta_html}
            </div>
            <p style="color: var(--text-secondary); font-size: 0.9rem; line-height: 1.6; margin-bottom: 1.25rem;">
              {_loc(lang, "Shown below are the sanitised source modules prepared without private Wi-Fi credentials. Note that Industrial_Testbench_Simulink.m programmatically constructs the Simulink model (the original .slx file is generated by executing that script), and repository packaging edits have not been re-run on hardware.", "Nachfolgend sind die bereinigten Quellcode-Module ohne private WLAN-Zugangsdaten dargestellt. Die originale Simulink-.slx-Datei wird über Industrial_Testbench_Simulink.m reproduziert; Paket-Anpassungen wurden nicht erneut auf der Hardware getestet.")}
            </p>

            <div class="tb-tab-bar" role="tablist" style="margin-bottom: 0.75rem;">
              <button type="button" class="filter-btn active" data-code-tab="ino" role="tab" aria-selected="true">firmware / Industrial_Testbench_V1.ino</button>
              <button type="button" class="filter-btn" data-code-tab="py" role="tab" aria-selected="false">gateway / Industrial_Testbench_OPCUA.py</button>
              <button type="button" class="filter-btn" data-code-tab="matlab" role="tab" aria-selected="false">matlab / Industrial_Testbench_HMI.m</button>
            </div>

            <div class="tb-code-viewer" data-code-panel="ino"><pre><code>{code_snippets['ino']}</code></pre></div>
            <div class="tb-code-viewer" data-code-panel="py" style="display: none;"><pre><code>{code_snippets['py']}</code></pre></div>
            <div class="tb-code-viewer" data-code-panel="matlab" style="display: none;"><pre><code>{code_snippets['matlab']}</code></pre></div>
          </div>

          <!-- Engineering Limitations & Potential Future Work -->
          <div class="tb-two-col" style="margin-top: 2.75rem;">
            <div class="tb-lim-card">
              <h3 class="tb-subhead">{_loc(lang, "Verified Technical Limitations", "Dokumentierte technische Grenzen")}</h3>
              <ul class="tb-clean-list">{lim_li}</ul>
            </div>
            <div class="tb-lim-card">
              <h3 class="tb-subhead">{_loc(lang, "Potential Future Developments", "Mögliche Weiterentwicklungen (Ausblick)")}</h3>
              <ul class="tb-clean-list">{fut_li}</ul>
            </div>
          </div>

          <!-- Bottom Back Navigation -->
          <div class="cert-bottom-back-bar" style="margin-top: 2.5rem;">
            <a href="{pfx}{lang}/projects/" class="btn btn-secondary">{back_lbl}</a>
          </div>
        </div>
      </section>
    </div>

    <!-- Real Experimental CSV Telemetry Payload -->
    <script type="application/json" id="tb-csv-data">{csv_json}</script>
    <script src="{pfx}js/industrial-testbench.js?v=20261208b"></script>
    """

    return render_html_shell(
        title=f"{p_title} | {site['site_name']}",
        description=p_desc,
        lang=lang,
        content=content,
        site=site,
        trans=trans,
        current_page=f"project-{project['id']}",
        depth=3,
    )
