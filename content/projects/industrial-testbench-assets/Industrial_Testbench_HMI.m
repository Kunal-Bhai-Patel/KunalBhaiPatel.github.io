function Industrial_Testbench_HMI
% INDUSTRIAL TESTBENCH V1.0 | MATLAB supervisory HMI
% HMI revision 1.1: fix read-only OPC UA Timeout property and preserve connection diagnostics.
% Local laboratory demonstrator: simulated thermal process on ESP32.
% Requires MATLAB + Industrial Communication Toolbox, gateway revision 0.2.
% Start Industrial_Testbench_OPCUA.py before launching this function.

endpoint = 'opc.tcp://127.0.0.1:4840/IndustrialTestbench';
ns = 2;                     % Match namespace index printed by Python
pollPeriod = 1;              % Nominal HMI polling period, seconds
freshLimit = 5;              % Maximum acceptable PV source age, seconds
commandTimeout = 12;         % HMI acknowledgement timeout, seconds

bg = [0.07 0.10 0.15]; panel = [0.12 0.16 0.22];
fg = [0.94 0.96 0.98]; muted = [0.65 0.72 0.80];
blue = [0.29 0.69 1.00]; amber = [1.00 0.70 0.28];
green = [0.32 0.85 0.55]; red = [1.00 0.39 0.39];
client = []; nodes = []; ticker = []; busy = false; closing = false;
healthy = false; pending = false; requested = NaN;
priorStatusTime = NaT; sentAt = 0; startClock = tic;
% Log columns: elapsed, SP, PV, error, valid, command register, source age
samples = zeros(0,7); states = strings(0,1); gatewayStates = strings(0,1);

fig = uifigure('Name','Industrial Testbench V1.0 | Supervisory HMI', ...
    'Position',[80 80 1140 720],'Color',bg,'CloseRequestFcn',@closeApp);
root = uigridlayout(fig,[5 1]);
root.RowHeight = {60,112,'1x',150,34};
root.Padding = [18 14 18 14]; root.RowSpacing = 10; root.BackgroundColor = bg;

header = uigridlayout(root,[2 2]); header.Layout.Row = 1;
header.RowHeight = {34,20}; header.ColumnWidth = {'1x',245};
header.Padding = [0 0 0 0]; header.BackgroundColor = bg;
a = makeLabel(header,'INDUSTRIAL TESTBENCH / V1.0',25,fg); a.FontWeight='bold';
a.Layout.Row=1; a.Layout.Column=1;
a = makeLabel(header,'THERMAL PROCESS CONTROL  |  ESP32 + OPC UA + MODBUS TCP',12,muted);
a.Layout.Row=2; a.Layout.Column=1;
linkLabel = makeLabel(header,'CONNECTING',18,amber); linkLabel.FontWeight='bold';
linkLabel.HorizontalAlignment='right'; linkLabel.Layout.Row=1; linkLabel.Layout.Column=2;
a=makeLabel(header,'LOCAL LAB / SIMULATED PLANT',11,muted); a.HorizontalAlignment='right';
a.Layout.Row=2; a.Layout.Column=2;

cards = uigridlayout(root,[1 4]); cards.Layout.Row=2;
cards.ColumnWidth={'1x','1x','1x','1x'}; cards.Padding=[0 0 0 0];
cards.BackgroundColor=bg;
spLabel = metric(cards,'CONFIRMED SETPOINT',blue,'-- °C');
pvLabel = metric(cards,'PROCESS TEMPERATURE',fg,'-- °C');
errLabel = metric(cards,'CONTROL ERROR',amber,'-- °C');
mbLabel = metric(cards,'MODBUS CONNECTION',muted,'UNKNOWN');

ax = uiaxes(root); ax.Layout.Row=3;
ax.Color=panel; ax.XColor=muted; ax.YColor=muted;
ax.GridColor=muted; ax.GridAlpha=0.16; ax.FontSize=12;
hold(ax,'on'); grid(ax,'on');
spLine = animatedline(ax,'Color',amber,'LineStyle','--','LineWidth',2,'MaximumNumPoints',1800);
pvLine = animatedline(ax,'Color',blue,'LineWidth',2.5,'MaximumNumPoints',1800);
xlabel(ax,'Elapsed time (s)','Color',fg); ylabel(ax,'Temperature (°C)','Color',fg);
title(ax,'Live process trend | OPC UA acquisition','Color',fg);
l = legend(ax,[spLine pvLine],{'Confirmed setpoint','Simulated temperature'},'Location','southeast');
l.Color=panel; l.TextColor=fg; l.EdgeColor=muted;
xlim(ax,[0 120]); ylim(ax,[20 80]);

controls = uigridlayout(root,[3 5]); controls.Layout.Row=4;
controls.RowHeight={23,39,39}; controls.ColumnWidth={170,150,155,150,'1x'};
controls.Padding=[10 8 10 8]; controls.BackgroundColor=panel;
a=makeLabel(controls,'REQUESTED SETPOINT (°C)',11,muted); a.Layout.Row=1; a.Layout.Column=1;
a=makeLabel(controls,'COMMAND FEEDBACK',11,muted); a.Layout.Row=1; a.Layout.Column=[3 5];
entry = uieditfield(controls,'numeric','Limits',[22 75],'Value',50, ...
    'ValueDisplayFormat','%.1f','FontSize',19,'BackgroundColor',bg,'FontColor',fg);
entry.Layout.Row=2; entry.Layout.Column=1;
apply = uibutton(controls,'Text','APPLY SETPOINT','FontWeight','bold', ...
    'BackgroundColor',blue,'FontColor',bg,'Enable','off','ButtonPushedFcn',@sendCommand);
apply.Layout.Row=2; apply.Layout.Column=2;
feedback = makeLabel(controls,'Ready / waiting for data',15,fg);
feedback.Layout.Row=2; feedback.Layout.Column=[3 5];
reconnect = uibutton(controls,'Text','Reconnect OPC UA','ButtonPushedFcn',@reconnectClient);
reconnect.Layout.Row=3; reconnect.Layout.Column=1;
export = uibutton(controls,'Text','Export CSV','ButtonPushedFcn',@exportLog);
export.Layout.Row=3; export.Layout.Column=2;
reset = uibutton(controls,'Text','Clear trend / log','ButtonPushedFcn',@clearLog);
reset.Layout.Row=3; reset.Layout.Column=3;
info = makeLabel(controls,'No commands sent yet.',12,muted); info.Layout.Row=3; info.Layout.Column=[4 5];
footer = makeLabel(root,'OPC UA: localhost:4840 | Modbus TCP: 502 | Poll: nominal 1 s | NoSecurity: local demo only',11,muted);
footer.Layout.Row=5;

% Start only after the UI and all shared state have been initialized.
ticker = timer('ExecutionMode','fixedSpacing','Period',pollPeriod, ...
    'TimerFcn',@pollData,'Name','IndustrialTestbenchHMI');
reconnectClient([],[]);
if ~closing && isvalid(ticker), start(ticker); end

    function a = makeLabel(parent,textValue,fontSize,colorValue)
        a=uilabel(parent,'Text',textValue,'FontSize',fontSize,'FontColor',colorValue);
    end

    function valueLabel = metric(parent,heading,colorValue,initialValue)
        g=uigridlayout(parent,[2 1]); g.RowHeight={25,'1x'};
        g.Padding=[13 9 13 9]; g.BackgroundColor=panel;
        h=makeLabel(g,heading,12,muted); h.FontWeight='bold';
        valueLabel=makeLabel(g,initialValue,28,colorValue); valueLabel.FontWeight='bold';
    end

    function reconnectClient(~,~)
        if busy || closing, return; end
        busy=true; guard=onCleanup(@releaseBusy); %#ok<NASGU>
        healthy=false; apply.Enable='off';
        if pending
            pending=false;
            feedback.Text='Previous command outcome unknown'; feedback.FontColor=amber;
        end
        try
            if ~isempty(client), disconnect(client); end
        catch
        end
        client=[]; nodes=[];
        try
            linkLabel.Text='CONNECTING'; linkLabel.FontColor=amber;
            client=opcua(endpoint); % Timeout is read-only for MATLAB OPC UA clients.
            connect(client);
            ids={'Setpoint','Temperature','ControlError','ModbusConnected', ...
                 'RequestedSetpoint','CommandStatus'};
            for k=1:numel(ids)
                n=opcuanode(ns,ids{k},client);
                if k==1, nodes=n; else, nodes(k)=n; end
            end
            linkLabel.Text='OPC UA CONNECTED'; linkLabel.FontColor=green;
            info.Text='Waiting for fresh gateway data';
        catch ME
            markOffline('OPC UA OFFLINE'); info.Text=ME.message;
            warning('HMI:ConnectFailed','OPC UA connection failed: %s',ME.message);
        end
    end

    function pollData(~,~)
        if busy || closing || ~isvalid(fig), return; end
        busy=true; guard=onCleanup(@releaseBusy); %#ok<NASGU>
        t=toc(startClock); sp=NaN; pv=NaN; err=NaN; cmd=NaN; age=NaN;
        rawStatus="Unavailable"; state="OPC UA offline";
        try
            if isempty(client) || isempty(nodes) || ~isConnected(client)
                error('HMI:Disconnected','OPC UA not connected. Use Reconnect OPC UA.');
            end
            [v,ts,~]=readValue(client,nodes);
            sp=double(v{1}); pv=double(v{2}); err=double(v{3});
            mb=logical(v{4}); cmd=double(v{5}); rawStatus=string(v{6});
            nowTime=datetime('now','TimeZone','local');
            sourceTime=ts(2);
            if isempty(sourceTime.TimeZone), sourceTime.TimeZone='local'; end
            age=seconds(nowTime-sourceTime);
            healthy=mb && isfinite(age) && age>=-2 && age<=freshLimit && ...
                all(isfinite([sp pv err]));
            linkLabel.Text='OPC UA CONNECTED'; linkLabel.FontColor=green;
            if healthy
                state="Online";
                spLabel.Text=sprintf('%.1f °C',sp); pvLabel.Text=sprintf('%.1f °C',pv);
                errLabel.Text=sprintf('%+.1f °C',err);
                mbLabel.Text='ONLINE'; mbLabel.FontColor=green;
            else
                if ~mb, state="Modbus offline"; else, state="Stale / invalid"; end
                markProcessStale(char(state));
            end
            if pending
                % Only accept a new gateway status, never an old Accepted value.
                isNew=~isnat(ts(6)) && ~isnat(priorStatusTime) && ts(6)>priorStatusTime;
                if isNew && startsWith(rawStatus,"Accepted") && healthy && abs(sp-requested)<0.05
                    pending=false; feedback.Text=sprintf('Accepted | %.1f °C confirmed',sp); feedback.FontColor=green;
                elseif isNew && (startsWith(rawStatus,"Rejected") || startsWith(rawStatus,"Failed"))
                    pending=false; feedback.Text=char(rawStatus); feedback.FontColor=red;
                elseif toc(startClock)-sentAt>commandTimeout
                    pending=false; feedback.Text='No confirmation | outcome unknown'; feedback.FontColor=amber;
                end
            end
            if healthy && ~pending && cmd==-1 && ~startsWith(rawStatus,"Pending")
                apply.Enable='on';
            else
                apply.Enable='off';
            end
            if ~pending
                info.Text=sprintf('Gateway: %s | PV age %.1f s',char(rawStatus),age);
            end
        catch ME
            markOffline('OPC UA OFFLINE');
            if ~strcmp(ME.identifier,'HMI:Disconnected') || strcmp(info.Text,'Waiting for fresh gateway data')
                info.Text=ME.message;
            end
            if pending && toc(startClock)-sentAt>commandTimeout
                pending=false; feedback.Text='No confirmation | outcome unknown'; feedback.FontColor=amber;
            end
        end
        if closing || ~isvalid(fig), return; end
        % Keep stale values out of the trend and clearly flag invalid log rows.
        if ~healthy, sp=NaN; pv=NaN; err=NaN; end
        samples(end+1,:)=[t sp pv err double(healthy) cmd age];
        states(end+1,1)=state; gatewayStates(end+1,1)=rawStatus;
        addpoints(spLine,t,sp); addpoints(pvLine,t,pv);
        xlim(ax,[max(0,t-120) max(120,t)]);
    end

    function sendCommand(~,~)
        if busy || closing || ~healthy || pending, return; end
        busy=true; guard=onCleanup(@releaseBusy); %#ok<NASGU>
        apply.Enable='off';
        try
            requested=round(entry.Value*10)/10;
            if ~isfinite(requested) || requested<22 || requested>75
                error('HMI:Range','Setpoint must be between 22 and 75 °C.');
            end
            [v,ts]=readValue(client,nodes([4 5 6]));
            if ~logical(v{1}) || double(v{2})~=-1 || startsWith(string(v{3}),"Pending")
                error('HMI:Busy','Gateway offline or another command is pending.');
            end
            priorStatusTime=ts(3); sentAt=toc(startClock);
            pending=true; feedback.Text=sprintf('Awaiting confirmation: %.1f °C',requested);
            feedback.FontColor=amber;
            writeValue(client,nodes(5),double(requested));
            info.Text='Command submitted over OPC UA';
        catch ME
            % A failed acknowledgement does not prove a command never executed.
            pending=false; feedback.Text='Command not confirmed'; feedback.FontColor=red;
            info.Text=ME.message;
        end
    end

    function markProcessStale(reason)
        healthy=false; apply.Enable='off';
        spLabel.Text='-- °C'; pvLabel.Text='-- °C'; errLabel.Text='-- °C';
        mbLabel.Text=upper(reason); mbLabel.FontColor=red;
    end

    function markOffline(reason)
        linkLabel.Text=reason; linkLabel.FontColor=red;
        markProcessStale('UNKNOWN');
    end

    function releaseBusy
        busy=false;
    end

    function exportLog(~,~)
        if isempty(samples), info.Text='No samples to export yet.'; return; end
        [name,folder]=uiputfile('*.csv','Export HMI log', ...
            ['HMI_Log_' datestr(now,'yyyymmdd_HHMMSS') '.csv']); %#ok<DATST>
        if isequal(name,0) || closing, return; end
        try
            T=array2table(samples,'VariableNames',{'Time_s','Setpoint_C','Temperature_C', ...
                'Error_C','DataValid','RequestedSetpoint_C','PV_SourceAge_s'});
            T.DataValid=logical(T.DataValid); T.ConnectionState=states;
            T.GatewayCommandStatus=gatewayStates;
            writetable(T,fullfile(folder,name)); info.Text=['Saved: ' name];
        catch ME
            info.Text=ME.message;
        end
    end

    function clearLog(~,~)
        if pending, info.Text='Wait for the current command first.'; return; end
        if busy, return; end
        samples=zeros(0,7); states=strings(0,1); gatewayStates=strings(0,1);
        clearpoints(spLine); clearpoints(pvLine); startClock=tic; xlim(ax,[0 120]);
        info.Text='Trend and unsaved log cleared';
    end

    function closeApp(~,~)
        closing=true;
        if ~isempty(ticker) && isvalid(ticker), stop(ticker); delete(ticker); end
        try
            if ~isempty(client), disconnect(client); end
        catch
        end
        delete(fig);
    end
end
