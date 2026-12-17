; ==============================================================================
; Installateur Windows grand public — IA_Elite v20.0 (Inno Setup 6, Bilingue FR / EN)
; 100 % autonome (DirectInput 8 + XInput Xbox + Multi-IA + Piper/Edge + Macros + INARA Local)
; ==============================================================================

#define MyAppName "IA_Elite"
#define MyAppVersion "20.0.1"
#define MyAppPublisher "Barbare Darko — Projet IA_Elite (Oscar)"
#define MyAppURL "https://github.com/Barbare-Darko/Elite-Dangerous-AI-Copilot-Oscar"

[Setup]
AppId={{8D6B4F12-9C3E-4A71-B5E2-1F4A92C80180}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={localappdata}\{#MyAppName}\app
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=Install_IA_Elite_v{#MyAppVersion}
SetupIconFile=ia_elite.ico
UninstallDisplayIcon={app}\installer\ia_elite.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableWelcomePage=no
ShowLanguageDialog=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
french.DesktopIconTask=Créer un raccourci IA_Elite sur le Bureau
english.DesktopIconTask=Create an IA_Elite Desktop shortcut
french.ShortcutGroup=Raccourcis :
english.ShortcutGroup=Shortcuts:
french.SetupEnvStatus=Préparation de l'environnement Python IA_Elite (2 à 4 min)...
english.SetupEnvStatus=Preparing IA_Elite Python environment (2 to 4 min)...
french.LaunchWizardDesc=Lancer l'assistant de première configuration IA_Elite
english.LaunchWizardDesc=Launch IA_Elite First-Time Setup Wizard

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIconTask}"; GroupDescription: "{cm:ShortcutGroup}"

[Files]
; Scripts principaux (config_oscar.json va dans defaults\ pour séparer code et données utilisateur)
Source: "..\IA_Elite.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\console_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\launcher_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\setup_wizard.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\binds_editor_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\DOCUMENTATION_FR.pdf"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\DOCUMENTATION_FR.md"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\DOCUMENTATION_EN.pdf"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\DOCUMENTATION_EN.md"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "config_oscar_defaut.json"; DestDir: "{app}\defaults"; DestName: "config_oscar.json"; Flags: ignoreversion

; Modules Python (exécuteur DirectInput natif, HOTAS DirectInput 8, PTT, fiches mémo, HUD, Vision...)
Source: "..\modules\*.py"; DestDir: "{app}\modules"; Flags: ignoreversion

; Données de référence usine (aucune donnée personnelle ni clé API)
Source: "..\data\catalogue_ed.json"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\actions_ed.json"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\actions_ed_en.json"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\personnalites.json"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\personnalites_en.json"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\macros_ed_en.json"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\codex_ed.json"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\ingenieurs_ed.json"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\i18n\*.json"; DestDir: "{app}\data\i18n"; Flags: ignoreversion

; Outils installateur & lanceur silencieux
Source: "setup_env.ps1"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "ia_elite.ico"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "Lancer_IA_Elite.vbs"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Raccourci unique IA_Elite (Lanceur global 3 boutons) avec icône personnalisée
Name: "{group}\IA_Elite"; Filename: "wscript.exe"; Parameters: """{app}\Lancer_IA_Elite.vbs"""; WorkingDir: "{app}"; IconFilename: "{app}\installer\ia_elite.ico"; Comment: "IA_Elite — AI Copilot for Elite Dangerous"
Name: "{group}\Documentation IA_Elite (FR)"; Filename: "{app}\DOCUMENTATION_FR.pdf"; Languages: french
Name: "{group}\IA_Elite Documentation (EN)"; Filename: "{app}\DOCUMENTATION_EN.pdf"; Languages: english
Name: "{group}\Désinstaller IA_Elite"; Filename: "{uninstallexe}"; Languages: french
Name: "{group}\Uninstall IA_Elite"; Filename: "{uninstallexe}"; Languages: english
Name: "{userdesktop}\IA_Elite"; Filename: "wscript.exe"; Parameters: """{app}\Lancer_IA_Elite.vbs"""; WorkingDir: "{app}"; IconFilename: "{app}\installer\ia_elite.ico"; Tasks: desktopicon; Comment: "IA_Elite — AI Copilot for Elite Dangerous"

[Run]
; 1. Obligatoire (avant l'écran final) : prépare Python, .venv, dépendances et langue initiale
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\installer\setup_env.ps1"" -AppDir ""{app}"" -Lang ""{language}"""; WorkingDir: "{app}"; StatusMsg: "{cm:SetupEnvStatus}"
; 2. Optionnel en fin d'installation (case cochée par défaut) : assistant de première configuration
Filename: "{app}\.venv\Scripts\pythonw.exe"; Parameters: """{app}\setup_wizard.py"""; WorkingDir: "{app}"; Description: "{cm:LaunchWizardDesc}"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
; Nettoyage complet de l'environnement virtuel Python et des caches générés après l'installation
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\modules\__pycache__"
Type: filesandordirs; Name: "{app}\defaults"
Type: dirifempty; Name: "{app}\modules"
Type: dirifempty; Name: "{app}\data\i18n"
Type: dirifempty; Name: "{app}\data"
Type: dirifempty; Name: "{app}\installer"
Type: dirifempty; Name: "{app}"

[Code]
function IsProtectedSystemDir(const RawDir: string): Boolean;
var
  D: string;
begin
  D := AddBackslash(LowerCase(Trim(RawDir)));
  Result :=
    (Pos('\program files\', D) > 0) or
    (Pos('\program files (x86)\', D) > 0) or
    (Pos('\windows\', D) > 0);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;

  if CurPageID = wpSelectDir then
  begin
    if IsProtectedSystemDir(WizardDirValue) then
    begin
      MsgBox(
        'Attention : ne choisissez pas "Program Files" ni un dossier système protégé.' + #13#10 + #13#10 +
        'IA_Elite doit impérativement être installé dans un dossier utilisateur (sans droits Administrateur) pour rester compatible avec DirectX et les raccourcis clavier/HOTAS.' + #13#10 +
        'Exemple recommandé : ' + ExpandConstant('{localappdata}\IA_Elite\app'),
        mbError, MB_OK
      );
      Result := False;
      Exit;
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  // Contrôle également les installations silencieuses avec /DIR=... (Audit M4)
  if IsProtectedSystemDir(WizardDirValue) then
  begin
    Result :=
      'Installation refusée dans un dossier système protégé (Program Files / Windows). ' +
      'Choisissez un dossier utilisateur, par exemple : ' + ExpandConstant('{localappdata}\IA_Elite\app');
  end;
end;

function InitializeUninstall(): Boolean;
begin
  Result := True;
  if (FindWindowByWindowName('IA_Elite — Console de bord (v20.0)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Flight Console (v20.0)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Lanceur (v20.0)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Launcher (v20.0)') <> 0) or
     (FindWindowByWindowName('IA_Elite V20 — Paramétreur de votre copilote (Autonome)') <> 0) or
     (FindWindowByWindowName('IA_Elite V20 — Copilot Settings (Standalone)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Console de bord (v19.2)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Lanceur (v19.2)') <> 0) or
     (FindWindowByWindowName('IA_Elite — Atelier Commandes & Binds Elite Dangerous') <> 0) then
  begin
    MsgBox(
      'Une fenêtre IA_Elite est actuellement ouverte.' + #13#10 + #13#10 +
      'Fermez IA_Elite (Console de bord, Lanceur, Paramétreur ou Atelier Commandes) avant de lancer la désinstallation.',
      mbError, MB_OK
    );
    Result := False;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir, RootDir: string;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataDir := ExpandConstant('{localappdata}\IA_Elite\data');
    RootDir := ExpandConstant('{localappdata}\IA_Elite');
    if DirExists(DataDir) then
    begin
      if MsgBox(
        'Souhaitez-vous également supprimer vos données personnelles IA_Elite (clés API, réglages, ordres vocaux, noms HOTAS, fiches mémo, personnalités, journal de bord) dans :' + #13#10 +
        DataDir + #13#10 + #13#10 +
        '(Vos fichiers .binds et sauvegardes Elite Dangerous ne seront jamais touchés.)' + #13#10 +
        '(Cliquez sur Non si vous prévoyez de réinstaller ou mettre à jour IA_Elite.)',
        mbConfirmation, MB_YESNO or MB_DEFBUTTON2
      ) = IDYES then
      begin
        DelTree(DataDir, True, True, True);
      end;
    end;
    // Supprime le dossier parent {localappdata}\IA_Elite uniquement s'il est désormais vide
    RemoveDir(RootDir);
  end;
end;
