; Region-Free Clock â€” ÑƒÑÑ‚Ð°Ð½Ð¾Ð²Ñ‰Ð¸Ðº (Inno Setup 6/7)
; Ð¡Ð±Ð¾Ñ€ÐºÐ°:  ISCC.exe installer\region-free-clock.iss
; Ð¢Ñ€ÐµÐ±ÑƒÐµÑ‚ Ð·Ð°Ñ€Ð°Ð½ÐµÐµ ÑÐ¾Ð±Ñ€Ð°Ð½Ð½Ñ‹Ð¹ dist\Region-Free-Clock\ (ÑÐ¼. region-free-clock.spec)

#define AppName "Region-Free Clock"
#define AppVersion "1.1.2"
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
russian.autostart=Ð—Ð°Ð¿ÑƒÑÐºÐ°Ñ‚ÑŒ Region-Free Clock Ð²Ð¼ÐµÑÑ‚Ðµ Ñ Windows
russian.autostartgroup=ÐÐ²Ñ‚Ð¾Ð·Ð°Ð¿ÑƒÑÐº:
russian.removeprefs=Ð£Ð´Ð°Ð»Ð¸Ñ‚ÑŒ Ñ‚Ð°ÐºÐ¶Ðµ Ð½Ð°ÑÑ‚Ñ€Ð¾Ð¹ÐºÐ¸ Ð¿Ñ€Ð¸Ð»Ð¾Ð¶ÐµÐ½Ð¸Ñ?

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
    ValueType: none; ValueName: "RegionFreeClock"; Flags: deletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
    ValueType: string; ValueName: "RF-Clock"; \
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
    { Ð’ Ñ‚Ð¸Ñ…Ð¾Ð¼ Ñ€ÐµÐ¶Ð¸Ð¼Ðµ Ð½Ð¸Ñ‡ÐµÐ³Ð¾ Ð½Ðµ ÑÐ¿Ñ€Ð°ÑˆÐ¸Ð²Ð°ÐµÐ¼ Ð¸ Ð½Ð°ÑÑ‚Ñ€Ð¾Ð¹ÐºÐ¸ Ð½Ðµ Ñ‚Ñ€Ð¾Ð³Ð°ÐµÐ¼. }
    if (not UninstallSilent)
       and (MsgBox(ExpandConstant('{cm:removeprefs}'), mbConfirmation,
                   MB_YESNO or MB_DEFBUTTON2) = IDYES) then
    begin
      DelTree(ExpandConstant('{userappdata}\RF-Clock'), True, True, True);
      DelTree(ExpandConstant('{userappdata}\RegionFreeClock'), True, True, True);
    end;
  end;
end;


