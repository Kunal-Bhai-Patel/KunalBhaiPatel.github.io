/**
 * Industrial Testbench V1.0 — Interactive Engineering Modules
 * Zero external dependencies. Vanilla HTML5 Canvas + SVG + Accessible Controls.
 * - Interactive SVG System Architecture Node & 9-Step Sequence Inspector
 * - Browser-Based Discrete PI Control & Euler PT1 Thermal Simulation (Not connected to physical hardware)
 * - Real Experimental CSV Chart Explorer (115-sample Step Validation + 707-row HMI Log with gap handling)
 * - Sanitised Source-Code Tab Switcher & Chart Enlarge Viewer
 */
(function () {
  'use strict';

  const pageRoot = document.getElementById('tbPageRoot');
  if (!pageRoot) return;

  const isDe = document.documentElement.lang === 'de';

  function getThemeColors() {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    return {
      isLight,
      bg: isLight ? '#ffffff' : '#0f1620',
      grid: isLight ? 'rgba(30, 41, 59, 0.08)' : 'rgba(148, 163, 184, 0.11)',
      axis: isLight ? '#475569' : '#94a3b8',
      text: isLight ? '#0f172a' : '#f1f5f9',
      sp: isLight ? '#d97706' : '#fbbf24',
      pv: isLight ? '#2563eb' : '#60a5fa',
      ref: isLight ? '#1e293b' : '#f1f5f9',
      heater: isLight ? '#059669' : '#34d399',
      dev: isLight ? '#7c3aed' : '#c084fc',
      invalidBg: isLight ? 'rgba(220, 38, 38, 0.14)' : 'rgba(248, 113, 113, 0.18)',
      invalidStroke: isLight ? '#dc2626' : '#f87171',
    };
  }

  // =========================================================================
  // 1. INTERACTIVE SYSTEM ARCHITECTURE & SEQUENCE INSPECTOR
  // =========================================================================
  const archNodesData = {
    hmi: {
      badge: isDe ? 'LEITEBENE · MATLAB R2026b HMI' : 'SUPERVISORY LAYER · MATLAB R2026b HMI',
      title: isDe ? 'MATLAB Supervisory HMI (Revision 1.1)' : 'MATLAB Supervisory HMI (Revision 1.1)',
      proto: 'OPC UA Client → opc.tcp://127.0.0.1:4840/IndustrialTestbench',
      summary: isDe
        ? 'Übergeordnete grafische Bedienoberfläche mit nominal 1-s-Abfrage, 120-s-Trendfenster, 5-s-Aktualitätsprüfung (Stale-Data-Limit), 12-s-Kommando-Timeout, Datenausblendung bei Kommunikationsausfall und CSV-Export.'
        : 'Supervisory GUI executing nominal 1 s fixed-spacing polls, 120 s rolling trends, 5 s source-age freshness checks, 12 s acknowledgement timeouts, invalid-data blanking, and structured CSV logging.',
      io: isDe
        ? 'Liest Setpoint, Temperature, ControlError, ModbusConnected, CommandStatus; schreibt RequestedSetpoint (22–75 °C).'
        : 'Reads Setpoint, Temperature, ControlError, ModbusConnected, CommandStatus; writes RequestedSetpoint (22–75 °C).',
      note: isDe
        ? 'Hinweis: Manuelles Reconnect-Verhalten nach Gateway-Neustart blieb als offener Punkt unbestätigt.'
        : 'Known limitation: reliable manual reconnection after restarting the Python gateway was not demonstrated.'
    },
    opcua: {
      badge: isDe ? 'PROTOKOLL · IEC 62541' : 'PROTOCOL · IEC 62541',
      title: isDe ? 'OPC UA Schnittstelle (TCP Port 4840)' : 'OPC UA Transport Layer (TCP Port 4840)',
      proto: 'opc.tcp://127.0.0.1:4840/IndustrialTestbench · urn:industrial:testbench:v1',
      summary: isDe
        ? 'Hierarchischer Namensraum unter IndustrialTestbench/ThermalProcess und Diagnostics. Trennt gewünschte Sollwertkommandos (RequestedSetpoint, Sentinel -1) sauber vom rückgelesenen Ist-Sollwert (Setpoint).'
        : 'Structured IEC 62541 information model under IndustrialTestbench/ThermalProcess and Diagnostics. Decouples supervisory command requests (RequestedSetpoint with -1 sentinel) from confirmed ESP32 Setpoint state.',
      io: isDe
        ? 'Datentypen: Double, Boolean, String · Sicherheitsprofil: NoSecurity (nur lokale Laborumgebung).'
        : 'Data types: Double, Boolean, String · Security policy: NoSecurity (localhost laboratory testing only).',
      note: isDe
        ? 'Qualitätscodes werden bei Modbus-Störungen nicht vollständig abgebildet; die HMI prüft zusätzlich ModbusConnected und PV-Alter.'
        : 'OPC UA quality codes are not mapped directly to Modbus faults; HMI checks ModbusConnected and PV source age independently.'
    },
    gateway: {
      badge: isDe ? 'PROTOKOLLWANDLER · PYTHON REV 0.2' : 'PROTOCOL GATEWAY · PYTHON REV 0.2',
      title: isDe ? 'Python Protocol Gateway (asyncua + PyModbus v3.11.1)' : 'Python Protocol Gateway (asyncua + PyModbus v3.11.1)',
      proto: 'OPC UA Server (4840) ↔ AsyncModbusTcpClient (502, Unit 1, timeout 3 s)',
      summary: isDe
        ? 'Übersetzt OPC-UA-Knoten bidirektional in Modbus-TCP-Register. Validiert Kommandos (22–75 °C), skaliert Werte mit Faktor 10 auf uint16, schreibt per FC06 und verifiziert die Übernahme direkt per Rücklesung (FC03).'
        : 'Bridges OPC UA variables and Modbus TCP registers every nominal 1 s. Validates requested setpoints (22–75 °C), scales by ×10 to uint16, writes single holding register via FC06, and confirms via FC03 readback.',
      io: isDe
        ? 'Kommando-Status: Ready → Pending → Accepted / Rejected / Failed.'
        : 'Command feedback states: Ready → Pending → Accepted / Rejected / Failed.',
      note: isDe
        ? 'Bei Kommunikationsfehler wird ModbusConnected auf False gesetzt; die Prozessvariablen behalten ihren letzten Wert.'
        : 'On Modbus fault, sets ModbusConnected = False while process nodes retain last cached readings.'
    },
    modbus: {
      badge: isDe ? 'FELDBUS / TCP · PORT 502' : 'INDUSTRIAL PROTOCOL · PORT 502',
      title: isDe ? 'Modbus TCP über 2,4 GHz WLAN (IEEE 802.11 b/g/n)' : 'Modbus TCP over 2.4 GHz Wi-Fi (IEEE 802.11 b/g/n)',
      proto: 'TCP Port 502 · IPv4 DHCP (STA) · FC03 / FC04 / FC06 · uint16 Big-Endian',
      summary: isDe
        ? 'Binärer Registeraustausch mit 0,1 °C Auflösung (Skalierungsfaktor 10). Holding-Register 0 (40001) für Sollwert (SP, R/W) und Input-Register 0 (30001) für Prozesstemperatur (PV, R).'
        : 'Register-based client-server transport at 0.1 °C encoding resolution (×10 scaling). Maps Holding Register 0 (40001) for Setpoint (R/W) and Input Register 0 (30001) for Process Temperature (R).',
      io: isDe
        ? 'Beispiel: Rohwert 700 = 70,0 °C · Inbetriebnahme-Ping: 4/4 Pakete, Ø 52 ms (min 14 ms, max 116 ms).'
        : 'Example: raw 700 = 70.0 °C · Commissioning ICMP test: 4/4 replies, 52 ms mean RTT (14–116 ms).',
      note: isDe
        ? 'Unverschlüsselte Laborverbindung im privaten Subnetz; WLAN ist nicht deterministisch.'
        : 'Unauthenticated laboratory network communication over non-deterministic 2.4 GHz Wi-Fi.'
    },
    esp32: {
      badge: isDe ? 'PHYSISCHE HARDWARE · IDEASPARK ESP-WROOM-32' : 'PHYSICAL HARDWARE · IDEASPARK ESP-WROOM-32',
      title: isDe ? 'ESP32 Embedded Controller & Simuliertes PT1-Modell' : 'ESP32 Embedded Controller & Mathematical PT1 Plant',
      proto: 'C++ Firmware Rev 0.5 · 100 ms PI Loop (10 Hz nominal) · I²C OLED 0x3C · UART 115200 bps',
      summary: isDe
        ? 'Physischer Dual-Core Xtensa LX6 Mikrocontroller. Führt einen diskreten PI-Regler (Kp=3,0, Ki=0,15) mit bedingtem Anti-Windup und ein explizites Euler-PT1-Modell (τ=20 s, K=0,6, Tamb=22 °C) lokal aus – unabhängig von Gateway/HMI.'
        : 'Physical dual-core Xtensa LX6 hardware running a discrete PI controller (Kp=3.0, Ki=0.15) with conditional anti-windup and an explicit Euler PT1 thermal model (τ=20 s, K=0.6, Tamb=22 °C) autonomously from the HMI.',
      io: isDe
        ? 'Startzustand nach Neustart: SP = 40,0 °C, PV = 22,0 °C · Erlaubter Bereich: 22–75 °C · OLED 128×64 über GPIO 21/22.'
        : 'Power-on / reboot defaults: SP = 40.0 °C, PV = 22.0 °C · Clamped range: 22–75 °C · I²C OLED 128×64 on GPIO 21/22.',
      note: isDe
        ? 'Es sind kein physischer Temperatursensor und kein physischer Heizer angeschlossen; nur das thermische Modell wird simuliert.'
        : 'No physical heater or temperature sensor is connected; the physical ESP32 executes both digital control and mathematical plant equations.'
    },
    simulink: {
      badge: isDe ? 'OFFLINE-VALIDIERUNG · NICHT IM ECHTZEITKREIS' : 'OFFLINE VALIDATION · NOT IN REAL-TIME LOOP',
      title: isDe ? 'MATLAB / Simulink Referenzmodell (ode4 · 0,1 s)' : 'MATLAB / Simulink Reference Model (ode4 · 0.1 s)',
      proto: 'Continuous Transfer Function G(s) = 0.6/(20s+1) + C(s) = 3 + 0.15/s',
      summary: isDe
        ? 'Unabhängiges kontinuierliches Vergleichsmodell für den ungesättigten 60 → 70 °C Arbeitspunkt: T(t) = 70 − 10·exp(−0,09t). Abweichung gegenüber 115 ESP32-Messwerten: RMSE 0,0253 °C, MAE 0,0181 °C, max. 0,0657 °C.'
        : 'Independent offline validation model at the unsaturated 60 → 70 °C operating point: T(t) = 70 − 10·exp(−0.09t). Verified close agreement across 115 ESP32 samples (RMSE 0.0253 °C, MAE 0.0181 °C).',
      io: isDe
        ? 'Läuft offline anhand exportierter CSV-Zeitstempel; keine Verbindung während des Livebetriebs.'
        : 'Runs offline against exported CSV timestamps; completely separate from real-time execution.',
      note: isDe
        ? 'Validiert die numerische Regelungs-Implementierung, nicht die Genauigkeit eines realen Sensors.'
        : 'Validates mathematical algorithm agreement, not physical thermal sensor accuracy.'
    }
  };

  const nodeButtons = document.querySelectorAll('[data-arch-node]');
  const archInspector = document.getElementById('tbArchInspector');

  function selectArchNode(key) {
    const info = archNodesData[key];
    if (!info || !archInspector) return;
    nodeButtons.forEach(btn => {
      const isSelected = btn.getAttribute('data-arch-node') === key;
      btn.classList.toggle('is-active', isSelected);
      btn.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
    });
    archInspector.innerHTML = `
      <div class="tb-inspector-badge">${info.badge}</div>
      <h3 class="tb-inspector-title">${info.title}</h3>
      <div class="tb-inspector-proto">${info.proto}</div>
      <p class="tb-inspector-summary">${info.summary}</p>
      <div class="tb-inspector-meta">
        <div><strong>${isDe ? 'Schnittstellen & Signale:' : 'Interfaces & Signals:'}</strong> ${info.io}</div>
        <div class="tb-inspector-note"><strong>${isDe ? 'Abgrenzung:' : 'Engineering Scope:'}</strong> ${info.note}</div>
      </div>
    `;
  }

  nodeButtons.forEach(btn => {
    btn.addEventListener('click', () => selectArchNode(btn.getAttribute('data-arch-node')));
  });
  if (nodeButtons.length) selectArchNode('gateway');

  // Architecture vs Sequence Mode Switcher
  const archModeBtns = document.querySelectorAll('[data-arch-view]');
  const archViewPanels = document.querySelectorAll('[data-arch-panel]');
  archModeBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.getAttribute('data-arch-view');
      archModeBtns.forEach(b => {
        const active = b === btn;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', active ? 'true' : 'false');
      });
      archViewPanels.forEach(panel => {
        panel.style.display = panel.getAttribute('data-arch-panel') === target ? 'block' : 'none';
      });
    });
  });

  // =========================================================================
  // 2. INTERACTIVE BROWSER CONTROL SIMULATION (EXACT ESP32 FIRMWARE MATH)
  // =========================================================================
  const simCanvas = document.getElementById('tbSimCanvas');
  if (simCanvas) {
    const ctx = simCanvas.getContext('2d');
    const spSlider = document.getElementById('simSpInput');
    const spNum = document.getElementById('simSpNum');
    const applyBtn = document.getElementById('simApplyBtn');
    const pauseBtn = document.getElementById('simPauseBtn');
    const resetBtn = document.getElementById('simResetBtn');
    const faultBtn = document.getElementById('simFaultBtn');
    const rebootBtn = document.getElementById('simRebootBtn');
    const speedSelect = document.getElementById('simSpeedSelect');
    const presetBtns = document.querySelectorAll('[data-sim-preset]');

    const outSp = document.getElementById('simValSp');
    const outReq = document.getElementById('simValReq');
    const outPv = document.getElementById('simValPv');
    const outErr = document.getElementById('simValErr');
    const outHeater = document.getElementById('simValHeater');
    const outReg = document.getElementById('simValReg');
    const outStatus = document.getElementById('simStatusBadge');
    const outTime = document.getElementById('simElapsedTime');

    // Exact firmware parameters from Industrial_Testbench_V1.ino
    const KP = 3.0;
    const KI = 0.15;
    const TAU = 20.0;
    const K_PLANT = 0.6;
    const T_AMB = 22.0;
    const DT = 0.1; // 100 ms firmware control interval

    let simState = {
      time: 0.0,
      setpoint: 40.0,
      requestedSp: 50.0,
      temperature: 22.0,
      integral: 0.0,
      heater: 0.0,
      error: 18.0,
      modbusFault: false,
      paused: false,
      speed: 2,
      history: [] // {t, sp, pv, u, valid}
    };

    function seedInitialHistory() {
      simState.history = [{
        t: 0,
        sp: Math.round(simState.setpoint * 10) / 10,
        pv: Math.round(simState.temperature * 10) / 10,
        u: simState.heater,
        valid: true
      }];
    }

    function stepFirmware(dt) {
      // 1. Control error
      let err = simState.setpoint - simState.temperature;
      const proportional = KP * err;

      // 2. Candidate integral & exact firmware conditional-integration anti-windup
      const candidate = simState.integral + KI * err * dt;
      const unsaturated = proportional + candidate;

      if (
        (unsaturated >= 0.0 && unsaturated <= 100.0) ||
        (unsaturated > 100.0 && err < 0.0) ||
        (unsaturated < 0.0 && err > 0.0)
      ) {
        simState.integral = candidate;
      }

      // 3. Actuator saturation 0–100 %
      simState.heater = Math.min(100.0, Math.max(0.0, proportional + simState.integral));

      // 4. Explicit Euler first-order thermal plant integration
      const dTdt = (T_AMB + K_PLANT * simState.heater - simState.temperature) / TAU;
      simState.temperature = simState.temperature + dTdt * dt;

      // 5. Post-step error update
      simState.error = simState.setpoint - simState.temperature;
      simState.time += dt;
    }

    function recordSample() {
      // Mimic 1 s HMI acquisition of uint16 scaled values (or NaN blanking when Modbus fault active)
      if (simState.modbusFault) {
        simState.history.push({ t: simState.time, sp: null, pv: null, u: null, valid: false });
      } else {
        const spQ = Math.round(simState.setpoint * 10) / 10;
        const pvQ = Math.round(simState.temperature * 10) / 10;
        simState.history.push({
          t: simState.time,
          sp: spQ,
          pv: pvQ,
          u: Math.round(simState.heater * 10) / 10,
          valid: true
        });
      }
      if (simState.history.length > 240) {
        simState.history.shift();
      }
    }

    function updateReadouts() {
      const spScaled = Math.round(simState.setpoint * 10);
      const pvScaled = Math.round(simState.temperature * 10);
      const spDisp = (spScaled / 10).toFixed(1);
      const pvDisp = (pvScaled / 10).toFixed(1);
      const errDisp = ((spScaled - pvScaled) / 10 >= 0 ? '+' : '') + ((spScaled - pvScaled) / 10).toFixed(1);

      outReq.textContent = `${simState.requestedSp.toFixed(1)} °C`;
      outTime.textContent = `t = ${simState.time.toFixed(1)} s`;

      if (simState.modbusFault) {
        outSp.textContent = '-- °C';
        outPv.textContent = '-- °C';
        outErr.textContent = '-- °C';
        outHeater.textContent = `${simState.heater.toFixed(1)} % (${isDe ? 'lokal' : 'local'})`;
        outReg.textContent = isDe ? 'HMI: MODBUS OFFLINE' : 'HMI: MODBUS OFFLINE';
        outStatus.textContent = isDe ? 'SIMULIERTE MODBUS-STÖRUNG (ESP32 läuft lokal weiter)' : 'SIMULATED MODBUS FAULT (ESP32 continues regulating locally)';
        outStatus.className = 'tb-sim-status is-fault';
        applyBtn.disabled = true;
      } else {
        outSp.textContent = `${spDisp} °C`;
        outPv.textContent = `${pvDisp} °C`;
        outErr.textContent = `${errDisp} °C`;
        outHeater.textContent = `${simState.heater.toFixed(1)} %`;
        outReg.textContent = `Hreg[0]=${spScaled} · Ireg[0]=${pvScaled}`;
        outStatus.textContent = simState.paused
          ? (isDe ? 'PAUSIERT' : 'PAUSED')
          : (isDe ? 'SIMULATION AKTIV · KONTINUIERLICHER REGELKREIS' : 'SIMULATION RUNNING · LOCAL BROWSER MODEL');
        outStatus.className = simState.paused ? 'tb-sim-status is-paused' : 'tb-sim-status is-online';
        applyBtn.disabled = false;
      }
    }

    function drawSimChart() {
      const rect = simCanvas.getBoundingClientRect();
      if (rect.width < 10) return;
      const dpr = window.devicePixelRatio || 1;
      const W = Math.round(rect.width);
      const H = Math.round(rect.height || 300);
      if (simCanvas.width !== W * dpr || simCanvas.height !== H * dpr) {
        simCanvas.width = W * dpr;
        simCanvas.height = H * dpr;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const c = getThemeColors();

      ctx.fillStyle = c.bg;
      ctx.fillRect(0, 0, W, H);

      const pad = { l: 50, r: 46, t: 18, b: 30 };
      const cw = W - pad.l - pad.r;
      const ch = H - pad.t - pad.b;

      // Time window (rolling 120 s like MATLAB HMI)
      const tMax = Math.max(120, simState.time);
      const tMin = Math.max(0, tMax - 120);
      const yMin = 15;
      const yMax = 80;

      const xPx = t => pad.l + ((t - tMin) / (tMax - tMin)) * cw;
      const yPxTemp = T => pad.t + (1 - (T - yMin) / (yMax - yMin)) * ch;
      const yPxHeater = u => pad.t + (1 - u / 100) * ch;

      // Grid lines
      ctx.strokeStyle = c.grid;
      ctx.lineWidth = 1;
      ctx.font = '11px ui-monospace, SFMono-Regular, monospace';
      for (let T = 20; T <= 80; T += 10) {
        const y = yPxTemp(T);
        ctx.beginPath();
        ctx.moveTo(pad.l, y);
        ctx.lineTo(W - pad.r, y);
        ctx.stroke();
        ctx.fillStyle = c.axis;
        ctx.textAlign = 'right';
        ctx.fillText(`${T}°`, pad.l - 6, y + 4);
      }

      // Secondary right axis for Heater %
      ctx.textAlign = 'left';
      for (let u = 0; u <= 100; u += 25) {
        const y = yPxHeater(u);
        ctx.fillStyle = c.heater;
        ctx.fillText(`${u}%`, W - pad.r + 6, y + 4);
      }

      // X ticks
      ctx.textAlign = 'center';
      const stepT = 20;
      const firstTick = Math.ceil(tMin / stepT) * stepT;
      for (let t = firstTick; t <= tMax; t += stepT) {
        const x = xPx(t);
        ctx.beginPath();
        ctx.moveTo(x, pad.t);
        ctx.lineTo(x, H - pad.b);
        ctx.stroke();
        ctx.fillStyle = c.axis;
        ctx.fillText(`${Math.round(t)}s`, x, H - 8);
      }

      const pts = simState.history.filter(p => p.t >= tMin - 2);
      if (!pts.length) return;

      // Draw Heater % area (subtle thin line)
      ctx.save();
      ctx.beginPath();
      let started = false;
      for (const p of pts) {
        if (!p.valid || p.u === null) {
          started = false;
          continue;
        }
        const x = xPx(p.t), y = yPxHeater(p.u);
        if (!started) { ctx.moveTo(x, y); started = true; }
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = c.heater;
      ctx.globalAlpha = 0.55;
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();

      // Draw Setpoint (dashed) breaking strictly across fault gaps
      ctx.save();
      ctx.setLineDash([6, 4]);
      ctx.strokeStyle = c.sp;
      ctx.lineWidth = 2;
      ctx.beginPath();
      started = false;
      for (const p of pts) {
        if (!p.valid || p.sp === null) {
          started = false;
          continue;
        }
        const x = xPx(p.t), y = yPxTemp(p.sp);
        if (!started) { ctx.moveTo(x, y); started = true; }
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();

      // Draw Simulated Process Temperature (solid) breaking strictly across fault gaps
      ctx.save();
      ctx.strokeStyle = c.pv;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      started = false;
      for (const p of pts) {
        if (!p.valid || p.pv === null) {
          started = false;
          continue;
        }
        const x = xPx(p.t), y = yPxTemp(p.pv);
        if (!started) { ctx.moveTo(x, y); started = true; }
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();

      // Axis frame
      ctx.strokeStyle = c.axis;
      ctx.lineWidth = 1;
      ctx.strokeRect(pad.l, pad.t, cw, ch);
    }

    let accumSec = 0;
    let accumSample = 0;
    let lastTs = null;
    let rafId = null;
    let isSimVisible = true;

    function simLoop(ts) {
      if (!simState.paused && isSimVisible) {
        if (lastTs === null) lastTs = ts;
        const realDt = Math.min(0.1, (ts - lastTs) / 1000);
        lastTs = ts;
        accumSec += realDt * simState.speed;

        while (accumSec >= DT) {
          stepFirmware(DT);
          accumSec -= DT;
          accumSample += DT;
          if (accumSample >= 0.5) {
            recordSample();
            accumSample = 0;
          }
        }
        updateReadouts();
        drawSimChart();
      } else {
        lastTs = null;
      }
      if (!simState.paused && isSimVisible) {
        rafId = requestAnimationFrame(simLoop);
      } else {
        rafId = null;
      }
    }

    function ensureLoop() {
      if (!simState.paused && isSimVisible && !rafId) {
        lastTs = null;
        rafId = requestAnimationFrame(simLoop);
      }
    }

    // Pause simulation cleanly when scrolled away to avoid wasted CPU
    if ('IntersectionObserver' in window) {
      const simObs = new IntersectionObserver(entries => {
        isSimVisible = entries[0].isIntersecting;
        if (isSimVisible) ensureLoop();
      }, { threshold: 0.05 });
      simObs.observe(simCanvas);
    }

    // Bind controls
    spSlider.addEventListener('input', () => {
      const val = Math.min(75, Math.max(22, parseFloat(spSlider.value) || 40));
      spNum.value = val.toFixed(1);
      simState.requestedSp = val;
      updateReadouts();
    });
    spNum.addEventListener('change', () => {
      const val = Math.round(Math.min(75, Math.max(22, parseFloat(spNum.value) || 40)) * 10) / 10;
      spNum.value = val.toFixed(1);
      spSlider.value = val;
      simState.requestedSp = val;
      updateReadouts();
    });

    applyBtn.addEventListener('click', () => {
      if (simState.modbusFault) return;
      const val = Math.round(Math.min(75, Math.max(22, parseFloat(spNum.value) || 40)) * 10) / 10;
      simState.requestedSp = val;
      simState.setpoint = val;
      recordSample();
      updateReadouts();
      drawSimChart();
    });

    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const mode = btn.getAttribute('data-sim-preset');
        if (mode === 'step60to70') {
          simState.time = 0;
          simState.setpoint = 70.0;
          simState.requestedSp = 70.0;
          simState.temperature = 60.0;
          simState.heater = (60.0 - T_AMB) / K_PLANT;
          simState.integral = simState.heater; // steady-state integral at 60 °C
          simState.modbusFault = false;
          spSlider.value = 70;
          spNum.value = '70.0';
          faultBtn.textContent = isDe ? 'Modbus-Störung simulieren' : 'Simulate Modbus Fault';
          seedInitialHistory();
        } else {
          const val = parseFloat(mode);
          if (!isNaN(val)) {
            spSlider.value = val;
            spNum.value = val.toFixed(1);
            simState.requestedSp = val;
            if (!simState.modbusFault) simState.setpoint = val;
          }
        }
        updateReadouts();
        drawSimChart();
      });
    });

    faultBtn.addEventListener('click', () => {
      simState.modbusFault = !simState.modbusFault;
      faultBtn.textContent = simState.modbusFault
        ? (isDe ? 'Modbus-Verbindung wiederherstellen' : 'Restore Modbus Connection')
        : (isDe ? 'Modbus-Störung simulieren' : 'Simulate Modbus Fault');
      faultBtn.classList.toggle('btn-danger-active', simState.modbusFault);
      recordSample();
      updateReadouts();
      drawSimChart();
    });

    rebootBtn.addEventListener('click', () => {
      // Exact ESP32 firmware reboot defaults: SP=40, PV=22, integral=0
      simState.setpoint = 40.0;
      simState.requestedSp = 40.0;
      simState.temperature = 22.0;
      simState.integral = 0.0;
      simState.heater = 0.0;
      simState.modbusFault = false;
      spSlider.value = 40;
      spNum.value = '40.0';
      faultBtn.textContent = isDe ? 'Modbus-Störung simulieren' : 'Simulate Modbus Fault';
      faultBtn.classList.remove('btn-danger-active');
      recordSample();
      updateReadouts();
      drawSimChart();
    });

    pauseBtn.addEventListener('click', () => {
      simState.paused = !simState.paused;
      pauseBtn.textContent = simState.paused ? (isDe ? 'Fortsetzen' : 'Resume') : (isDe ? 'Pausieren' : 'Pause');
      updateReadouts();
      ensureLoop();
    });

    resetBtn.addEventListener('click', () => {
      simState.time = 0.0;
      simState.setpoint = 40.0;
      simState.requestedSp = 50.0;
      simState.temperature = 22.0;
      simState.integral = 0.0;
      simState.heater = 0.0;
      simState.modbusFault = false;
      simState.paused = false;
      spSlider.value = 50;
      spNum.value = '50.0';
      pauseBtn.textContent = isDe ? 'Pausieren' : 'Pause';
      faultBtn.textContent = isDe ? 'Modbus-Störung simulieren' : 'Simulate Modbus Fault';
      faultBtn.classList.remove('btn-danger-active');
      seedInitialHistory();
      updateReadouts();
      drawSimChart();
      ensureLoop();
    });

    speedSelect.addEventListener('change', () => {
      simState.speed = parseFloat(speedSelect.value) || 2;
    });

    seedInitialHistory();
    updateReadouts();
    drawSimChart();
    ensureLoop();

    // Redraw on theme toggle or window resize
    const themeObserver = new MutationObserver(() => {
      drawSimChart();
      if (typeof refreshExpLegend === 'function') refreshExpLegend();
      if (typeof drawExpChart === 'function') drawExpChart();
    });
    themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    window.addEventListener('resize', () => {
      drawSimChart();
      if (typeof drawExpChart === 'function') drawExpChart();
    });
  }

  // =========================================================================
  // 3. EXPERIMENTAL CSV INTERACTIVE CHART EXPLORER
  // =========================================================================
  const csvScript = document.getElementById('tb-csv-data');
  const expCanvas = document.getElementById('tbExpCanvas');
  var drawExpChart = null;
  var refreshExpLegend = null;

  if (csvScript && expCanvas) {
    const csvData = JSON.parse(csvScript.textContent);
    const expCtx = expCanvas.getContext('2d');
    const expTooltip = document.getElementById('tbExpTooltip');
    const tabBtns = document.querySelectorAll('[data-exp-tab]');
    const zoomContainer = document.getElementById('tbExpZoomBar');
    const toggleDevWrap = document.getElementById('tbExpDevToggleWrap');
    const toggleDevChk = document.getElementById('tbExpShowDev');
    const legendEl = document.getElementById('tbExpLegend');
    const fullscreenBtn = document.getElementById('tbExpFullscreenBtn');
    const explorerBox = document.getElementById('tbExpExplorerBox');

    let currentTab = 'step'; // 'step' | 'hmi'
    let zoomRange = [0, 120];
    let showDeviation = false;
    let renderedGeo = { pad: null, cw: 0, ch: 0, tMin: 0, tMax: 120, pts: [] };

    const zoomPresets = {
      step: [
        { label: isDe ? 'Gesamt (0–120 s)' : 'Full (0–120 s)', range: [0, 120] },
        { label: isDe ? 'Anstieg (0–50 s)' : 'Rise Transient (0–50 s)', range: [0, 50] },
        { label: isDe ? 'Ausregelung (35–120 s)' : 'Settling Band (35–120 s)', range: [35, 120] }
      ],
      hmi: [
        { label: isDe ? 'Gesamt (0–720 s)' : 'Full Session (0–720 s)', range: [0, 725] },
        { label: isDe ? 'Störungsfenster (105–155 s)' : 'Fault Window (105–155 s)', range: [105, 155] },
        { label: isDe ? 'Sollwertsprünge (325–500 s)' : 'Step Transitions (325–500 s)', range: [325, 500] }
      ]
    };

    function renderZoomButtons() {
      const presets = zoomPresets[currentTab];
      zoomContainer.innerHTML = presets.map((p, idx) =>
        `<button type="button" class="filter-btn ${idx === 0 ? 'active' : ''}" data-zoom-idx="${idx}">${p.label}</button>`
      ).join('');
      zoomRange = presets[0].range;
      zoomContainer.querySelectorAll('button').forEach(b => {
        b.addEventListener('click', () => {
          const i = parseInt(b.getAttribute('data-zoom-idx'), 10);
          zoomRange = presets[i].range;
          zoomContainer.querySelectorAll('button').forEach(btn => btn.classList.toggle('active', btn === b));
          drawExpChart();
        });
      });
    }

    function updateLegend() {
      const c = getThemeColors();
      if (currentTab === 'step') {
        toggleDevWrap.style.display = 'inline-flex';
        legendEl.innerHTML = `
          <span><i style="background:${c.sp}"></i> ${isDe ? 'Sollwert (70 °C)' : 'Setpoint (70 °C)'}</span>
          <span><i style="background:${c.pv}"></i> ${isDe ? 'ESP32 Messwerte (115 Proben)' : 'ESP32 Recorded (115 samples)'}</span>
          <span><i style="background:${c.ref}"></i> ${isDe ? 'Analytische/Simulink-Referenz' : 'Analytical / Simulink Reference'}</span>
          ${showDeviation ? `<span><i style="background:${c.dev}"></i> ${isDe ? 'Abweichung (°C)' : 'Deviation (°C)'}</span>` : ''}
        `;
      } else {
        toggleDevWrap.style.display = 'none';
        legendEl.innerHTML = `
          <span><i style="background:${c.sp}"></i> ${isDe ? 'Bestätigter Sollwert' : 'Confirmed Setpoint'}</span>
          <span><i style="background:${c.pv}"></i> ${isDe ? 'Simulierte Prozesstemperatur (704 gültig)' : 'Simulated Temperature (704 valid)'}</span>
          <span><i style="background:${c.invalidStroke}"></i> ${isDe ? 'Ungültige Zeilen / Unterbrechung (3 Proben)' : 'Invalid Samples / Comms Gap (3 rows)'}</span>
        `;
      }
    }
    refreshExpLegend = updateLegend;

    drawExpChart = function () {
      const rect = expCanvas.getBoundingClientRect();
      if (rect.width < 10) return;
      const dpr = window.devicePixelRatio || 1;
      const W = Math.round(rect.width);
      const H = Math.round(rect.height || 360);
      if (expCanvas.width !== W * dpr || expCanvas.height !== H * dpr) {
        expCanvas.width = W * dpr;
        expCanvas.height = H * dpr;
      }
      expCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const c = getThemeColors();

      expCtx.fillStyle = c.bg;
      expCtx.fillRect(0, 0, W, H);

      const pad = { l: 52, r: currentTab === 'step' && showDeviation ? 56 : 24, t: 22, b: 36 };
      const cw = W - pad.l - pad.r;
      const ch = H - pad.t - pad.b;

      const tMin = zoomRange[0];
      const tMax = zoomRange[1];

      let yMin, yMax, yStep;
      if (currentTab === 'step') {
        yMin = 58;
        yMax = 72;
        yStep = 2;
      } else {
        yMin = 18;
        yMax = 80;
        yStep = 10;
      }

      const xPx = t => pad.l + ((t - tMin) / (tMax - tMin)) * cw;
      const yPx = T => pad.t + (1 - (T - yMin) / (yMax - yMin)) * ch;

      // Grid & Y labels
      expCtx.strokeStyle = c.grid;
      expCtx.lineWidth = 1;
      expCtx.font = '11px ui-monospace, SFMono-Regular, monospace';
      for (let T = yMin; T <= yMax; T += yStep) {
        const y = yPx(T);
        expCtx.beginPath();
        expCtx.moveTo(pad.l, y);
        expCtx.lineTo(W - pad.r, y);
        expCtx.stroke();
        expCtx.fillStyle = c.axis;
        expCtx.textAlign = 'right';
        expCtx.fillText(`${T}°C`, pad.l - 8, y + 4);
      }

      // X ticks
      const span = tMax - tMin;
      const tStep = span <= 60 ? 10 : span <= 200 ? 20 : 100;
      const firstT = Math.ceil(tMin / tStep) * tStep;
      expCtx.textAlign = 'center';
      for (let t = firstT; t <= tMax; t += tStep) {
        const x = xPx(t);
        expCtx.beginPath();
        expCtx.moveTo(x, pad.t);
        expCtx.lineTo(x, H - pad.b);
        expCtx.stroke();
        expCtx.fillStyle = c.axis;
        expCtx.fillText(`${t} s`, x, H - 10);
      }

      if (currentTab === 'step') {
        const pts = csvData.step;
        renderedGeo = { pad, cw, ch, tMin, tMax, pts };

        // Rise Time & Settling vertical reference markers
        const riseT = 24.55;
        const settleT = 40.98;
        [
          { t: riseT, lbl: 'tr 24.55s' },
          { t: settleT, lbl: 'ts 40.98s' }
        ].forEach(m => {
          if (m.t >= tMin && m.t <= tMax) {
            const mx = xPx(m.t);
            expCtx.save();
            expCtx.setLineDash([3, 3]);
            expCtx.strokeStyle = c.axis;
            expCtx.beginPath();
            expCtx.moveTo(mx, pad.t);
            expCtx.lineTo(mx, H - pad.b);
            expCtx.stroke();
            expCtx.fillStyle = c.axis;
            expCtx.textAlign = 'left';
            expCtx.fillText(m.lbl, mx + 4, pad.t + 14);
            expCtx.restore();
          }
        });

        // Continuous analytical / Simulink curve T(t) = 70 - 10 exp(-0.09t)
        expCtx.save();
        expCtx.beginPath();
        for (let t = Math.max(0, tMin); t <= tMax; t += 0.25) {
          const val = 70.0 - 10.0 * Math.exp(-0.09 * t);
          const x = xPx(t), y = yPx(val);
          if (t === Math.max(0, tMin)) expCtx.moveTo(x, y);
          else expCtx.lineTo(x, y);
        }
        expCtx.strokeStyle = c.ref;
        expCtx.lineWidth = 2.2;
        expCtx.stroke();
        expCtx.restore();

        // Setpoint line 70 C
        expCtx.save();
        expCtx.setLineDash([6, 4]);
        expCtx.strokeStyle = c.sp;
        expCtx.lineWidth = 1.8;
        expCtx.beginPath();
        expCtx.moveTo(pad.l, yPx(70));
        expCtx.lineTo(W - pad.r, yPx(70));
        expCtx.stroke();
        expCtx.restore();

        // Optional Deviation Curve on right axis [-0.1, +0.1]
        if (showDeviation) {
          const yDev = d => pad.t + (1 - (d - (-0.1)) / 0.2) * ch;
          expCtx.save();
          expCtx.fillStyle = c.dev;
          expCtx.textAlign = 'left';
          [-0.08, 0, 0.08].forEach(d => {
            expCtx.fillText(`${d >= 0 ? '+' : ''}${d.toFixed(2)}`, W - pad.r + 6, yDev(d) + 4);
          });
          expCtx.beginPath();
          let started = false;
          for (const p of pts) {
            if (p.t < tMin || p.t > tMax) continue;
            const x = xPx(p.t), y = yDev(p.dev);
            if (!started) { expCtx.moveTo(x, y); started = true; }
            else expCtx.lineTo(x, y);
          }
          expCtx.strokeStyle = c.dev;
          expCtx.lineWidth = 1.6;
          expCtx.stroke();
          expCtx.restore();
        }

        // Recorded ESP32 markers (115 actual samples)
        expCtx.fillStyle = c.pv;
        for (const p of pts) {
          if (p.t < tMin || p.t > tMax) continue;
          expCtx.beginPath();
          expCtx.arc(xPx(p.t), yPx(p.esp), 3.1, 0, Math.PI * 2);
          expCtx.fill();
        }
      } else {
        const pts = csvData.hmi;
        renderedGeo = { pad, cw, ch, tMin, tMax, pts };

        // Highlight invalid segments (DataValid == 0) in light red shading
        expCtx.save();
        for (const p of pts) {
          if (p.valid === 0 && p.t >= tMin && p.t <= tMax) {
            const x = xPx(p.t);
            expCtx.fillStyle = c.invalidBg;
            expCtx.fillRect(x - 3, pad.t, 6, ch);
            expCtx.strokeStyle = c.invalidStroke;
            expCtx.beginPath();
            expCtx.moveTo(x, pad.t);
            expCtx.lineTo(x, H - pad.b);
            expCtx.stroke();
          }
        }
        expCtx.restore();

        // Confirmed Setpoint (strictly broken when valid == 0 or null)
        expCtx.save();
        expCtx.setLineDash([6, 4]);
        expCtx.strokeStyle = c.sp;
        expCtx.lineWidth = 1.8;
        expCtx.beginPath();
        let started = false;
        for (const p of pts) {
          if (p.t < tMin - 5 || p.t > tMax + 5) { started = false; continue; }
          if (p.valid === 0 || p.sp === null) { started = false; continue; }
          const x = Math.min(W - pad.r, Math.max(pad.l, xPx(p.t)));
          const y = yPx(p.sp);
          if (!started) { expCtx.moveTo(x, y); started = true; }
          else expCtx.lineTo(x, y);
        }
        expCtx.stroke();
        expCtx.restore();

        // Simulated Process Temp (strictly broken across invalid intervals!)
        expCtx.save();
        expCtx.strokeStyle = c.pv;
        expCtx.lineWidth = 2.3;
        expCtx.beginPath();
        started = false;
        for (const p of pts) {
          if (p.t < tMin - 5 || p.t > tMax + 5) { started = false; continue; }
          if (p.valid === 0 || p.pv === null) { started = false; continue; }
          const x = Math.min(W - pad.r, Math.max(pad.l, xPx(p.t)));
          const y = yPx(p.pv);
          if (!started) { expCtx.moveTo(x, y); started = true; }
          else expCtx.lineTo(x, y);
        }
        expCtx.stroke();
        expCtx.restore();
      }

      expCtx.strokeStyle = c.axis;
      expCtx.lineWidth = 1;
      expCtx.strokeRect(pad.l, pad.t, cw, ch);
    };

    // Hover Tooltip Handler
    expCanvas.addEventListener('mousemove', e => {
      if (!renderedGeo.pad || !renderedGeo.pts.length) return;
      const rect = expCanvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const { pad, cw, tMin, tMax, pts } = renderedGeo;
      if (mx < pad.l || mx > rect.width - pad.r) {
        expTooltip.style.display = 'none';
        return;
      }
      const hoverT = tMin + ((mx - pad.l) / cw) * (tMax - tMin);
      let best = null;
      let bestDist = Infinity;
      for (const p of pts) {
        const d = Math.abs(p.t - hoverT);
        if (d < bestDist) { bestDist = d; best = p; }
      }
      if (!best) return;

      if (currentTab === 'step') {
        expTooltip.innerHTML = `
          <div><strong>t = ${best.t.toFixed(2)} s</strong></div>
          <div>${isDe ? 'Sollwert' : 'Setpoint'}: ${best.sp.toFixed(1)} °C</div>
          <div>ESP32: ${best.esp.toFixed(1)} °C</div>
          <div>${isDe ? 'Referenz' : 'Reference'}: ${best.ref.toFixed(4)} °C</div>
          <div>${isDe ? 'Abweichung' : 'Deviation'}: ${best.dev >= 0 ? '+' : ''}${best.dev.toFixed(4)} °C</div>
        `;
      } else {
        if (best.valid === 0) {
          expTooltip.innerHTML = `
            <div style="color:#f87171;"><strong>t = ${best.t.toFixed(2)} s · INVALID (DataValid=0)</strong></div>
            <div>${isDe ? 'Status' : 'State'}: ${best.st}</div>
            <div>${isDe ? 'Alter' : 'PV Age'}: ${best.age.toFixed(2)} s</div>
            <div>${isDe ? 'Gateway' : 'Gateway'}: ${best.gw}</div>
          `;
        } else {
          expTooltip.innerHTML = `
            <div><strong>t = ${best.t.toFixed(2)} s</strong> (${best.st})</div>
            <div>SP: ${best.sp.toFixed(1)} °C · PV: ${best.pv.toFixed(1)} °C</div>
            <div>${isDe ? 'Regelfehler' : 'Error'}: ${best.err >= 0 ? '+' : ''}${best.err.toFixed(1)} °C</div>
            <div>${isDe ? 'Gateway' : 'Gateway'}: ${best.gw}</div>
          `;
        }
      }
      expTooltip.style.display = 'block';
    });

    expCanvas.addEventListener('mouseleave', () => {
      expTooltip.style.display = 'none';
    });

    tabBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        currentTab = btn.getAttribute('data-exp-tab');
        tabBtns.forEach(b => {
          const active = b === btn;
          b.classList.toggle('active', active);
          b.setAttribute('aria-selected', active ? 'true' : 'false');
        });
        renderZoomButtons();
        updateLegend();
        drawExpChart();
      });
    });

    if (toggleDevChk) {
      toggleDevChk.addEventListener('change', () => {
        showDeviation = toggleDevChk.checked;
        updateLegend();
        drawExpChart();
      });
    }

    if (fullscreenBtn && explorerBox) {
      fullscreenBtn.addEventListener('click', () => {
        const isExpanded = explorerBox.classList.toggle('is-fullscreen');
        fullscreenBtn.textContent = isExpanded
          ? (isDe ? 'Ansicht schließen ✕' : 'Exit Full View ✕')
          : (isDe ? 'Vollbild-Diagramm ⤢' : 'Enlarge Chart ⤢');
        setTimeout(() => drawExpChart(), 50);
      });
    }

    renderZoomButtons();
    updateLegend();
    drawExpChart();
  }

  // =========================================================================
  // 4. SANITISED SOURCE CODE TAB SWITCHER
  // =========================================================================
  const codeTabs = document.querySelectorAll('[data-code-tab]');
  const codePanels = document.querySelectorAll('[data-code-panel]');
  codeTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const target = tab.getAttribute('data-code-tab');
      codeTabs.forEach(t => {
        const active = t === tab;
        t.classList.toggle('active', active);
        t.setAttribute('aria-selected', active ? 'true' : 'false');
      });
      codePanels.forEach(p => {
        p.style.display = p.getAttribute('data-code-panel') === target ? 'block' : 'none';
      });
    });
  });
})();
