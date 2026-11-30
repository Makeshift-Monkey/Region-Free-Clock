; Region-Free Clock — установщик (Inno Setup 6/7)
; Сборка:  ISCC.exe installer\region-free-clock.iss
; Требует заранее собранный dist\Region-Free-Clock\ (см. region-free-clock.spec)

#define AppName "Region-Free Clock"
#define AppVersion "1.0.0"
#define AppExe "Region-Free-Clock.exe"
#define AppPublisher "Makeshift Monkey"
#define AppUrl "https://github.com/Makeshift-Monkey/Region-Free-Clock"

[Setup]
AppId={{8F3C2A54-6B1E-4C7D-9E2A-4D5B6C7A8E90}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}/issues
AppUpdatesURL={#AppUrl}/releases
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=output
OutputBaseFilename=Region-Free-Clock-Setup-{#AppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE
MinVersion=10.0
CloseApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[CustomMessages]
english.autostart=Start Region-Free Clock with Windows
english.autostartgroup=Startup:
english.removeprefs=Also delete the application settings?
russian.autostart=Запускать Region-Free Clock вместе с Windows
russian.autostartgroup=Автозапуск:
russian.removeprefs=Удалить также настройки приложения?

[Tasks]
Name: "autostart"; Description: "{cm:autostart}"; GroupDescription: "{cm:autostartgroup}"
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\Region-Free-Clock\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "..\LICENSE.LGPL3.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD-PARTY-NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
    ValueType: string; ValueName: "RegionFreeClock"; \
    ValueData: """{app}\{#AppExe}"""; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; \
    Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "taskkill.exe"; Parameters: "/IM {#AppExe} /F"; Flags: runhidden; \
    RunOnceId: "StopApp"

[Code]
procedure StopRunningApp();
var
  ResultCode: Integer;
begin
  Exec('taskkill.exe', '/IM {#AppExe} /F', '', SW_HIDE, ewWaitUntilTerminated,
       ResultCode);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  StopRunningApp();
  Result := '';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    StopRunningApp();
  if CurUninstallStep = usPostUninstall then
  begin
    { В тихом режиме ничего не спрашиваем и настройки не трогаем. }
    if (not UninstallSilent)
       and (MsgBox(ExpandConstant('{cm:removeprefs}'), mbConfirmation,
                   MB_YESNO or MB_DEFBUTTON2) = IDYES) then
      DelTree(ExpandConstant('{userappdata}\RegionFreeClock'), True, True, True);
  end;
end;
