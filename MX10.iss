[Setup]
AppId=MX10PrintStudio
AppName=MX10 Print Studio
AppVersion=1.0.1
DefaultDirName={autopf}\MX10 Print Studio
DefaultGroupName=MX10 Print Studio
PrivilegesRequired=admin
OutputBaseFilename=MX10_Print_Studio_v1.0.1_Setup
SetupIconFile=mx10.ico
UninstallDisplayIcon={app}\MX10_Print_Studio.exe
CloseApplications=yes
[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
[Tasks]
Name: "startup"; Description: "Iniciar con Windows"
[Files]
Source: "dist\MX10_Print_Studio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "Registrar_MX10.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "Quitar_MX10.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements-build-snapshot.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "third_party_licenses\*"; DestDir: "{app}\third_party_licenses"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\MX10 Print Studio"; Filename: "{app}\MX10_Print_Studio.exe"
Name: "{group}\Configuración"; Filename: "{app}\MX10_Print_Studio.exe"; Parameters: "--config"
Name: "{commonstartup}\MX10 Print Studio"; Filename: "{app}\MX10_Print_Studio.exe"; Tasks: startup
[UninstallRun]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File ""{app}\Quitar_MX10.ps1"""; Flags: runhidden waituntilterminated; RunOnceId: "RemoveMX10Queue"

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
  Params: String;
begin
  if CurStep = ssPostInstall then
  begin
    if not ExecAsOriginalUser(ExpandConstant('{app}\MX10_Print_Studio.exe'), '', ExpandConstant('{app}'), SW_HIDE, ewNoWait, ResultCode) then
    begin
      MsgBox('No se pudo iniciar MX10 Print Studio. Código: ' + IntToStr(ResultCode), mbError, MB_OK);
      exit;
    end;
    Params := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + ExpandConstant('{app}\Registrar_MX10.ps1') + '"';
    if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'), Params, ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, ResultCode) then
      MsgBox('No se pudo ejecutar el registro de la impresora. Código: ' + IntToStr(ResultCode), mbError, MB_OK)
    else if ResultCode <> 0 then
      MsgBox('El programa se instaló, pero no se pudo registrar la impresora. Consulte registro_instalacion.log en la carpeta del programa. Código: ' + IntToStr(ResultCode), mbError, MB_OK);
  end;
end;
