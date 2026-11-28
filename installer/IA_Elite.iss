; ==============================================================================
; Installateur Windows grand public — IA_Elite v18.0 (Inno Setup 6, 100 % FR)
; Installation en espace utilisateur (PrivilegesRequired=lowest, zéro admin)
; ==============================================================================

#define MyAppName "IA_Elite"
#define MyAppVersion "18.0"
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

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci IA_Elite sur le Bureau"; GroupDescription: "Raccourcis :"

[Files]
; Scripts principaux (note : config_oscar.json va dans defaults\ pour séparer code & données utilisateur)
Source: "..\IA_Elite.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\console_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\launcher_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\setup_wizard.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\sync_binds.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\sync_binds_gui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\DOCUMENTATION_FR.pdf"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\DOCUMENTATION_FR.md"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\config_oscar.json"; DestDir: "{app}\defaults"; Flags: ignoreversion

; Modules Python
Source: "..\modules\*.py"; DestDir: "{app}\modules"; Flags: ignoreversion

; Données de référence (non personnelles : .vap, .binds de réf, codex, personnalités, commandes, i18n)
Source: "..\data\Barbare Darko-Profile.vap"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\HOTAS TOUS MODES.4.2.binds"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\commandes_vaisseau.txt"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\personnalites.json"; DestDir: "{app}\data"; Flags: ignoreversion
Source: "..\data\codex_ed.json"; DestDir: "{app}\data"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\data\i18n\*.json"; DestDir: "{app}\data\i18n"; Flags: ignoreversion

; Outils installateur & lanceur silencieux
Source: "setup_env.ps1"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "ia_elite.ico"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "Lancer_IA_Elite.vbs"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Raccourci unique IA_Elite (Lanceur global 3 boutons) avec icône personnalisée
Name: "{group}\IA_Elite"; Filename: "wscript.exe"; Parameters: """{app}\Lancer_IA_Elite.vbs"""; WorkingDir: "{app}"; IconFilename: "{app}\installer\ia_elite.ico"; Comment: "Lancer, paramétrer ou synchroniser IA_Elite"
Name: "{group}\Documentation IA_Elite (FR)"; Filename: "{app}\DOCUMENTATION_FR.pdf"
Name: "{group}\Désinstaller IA_Elite"; Filename: "{uninstallexe}"
Name: "{userdesktop}\IA_Elite"; Filename: "wscript.exe"; Parameters: """{app}\Lancer_IA_Elite.vbs"""; WorkingDir: "{app}"; IconFilename: "{app}\installer\ia_elite.ico"; Tasks: desktopicon; Comment: "Lancer, paramétrer ou synchroniser IA_Elite"

[Run]
; 1. Obligatoire (avant l'écran final) : prépare Python, .venv, dépendances et données initiales
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\installer\setup_env.ps1"" -AppDir ""{app}"" -VoiceAttackPath ""{code:GetVoiceAttackPath}"""; WorkingDir: "{app}"; StatusMsg: "Préparation de l'environnement Python IA_Elite (2 à 4 min)..."
; 2. Optionnel en fin d'installation (case cochée par défaut) : assistant de première configuration
Filename: "{app}\.venv\Scripts\pythonw.exe"; Parameters: """{app}\setup_wizard.py"" ""{code:GetVoiceAttackPath}"""; WorkingDir: "{app}"; Description: "Lancer l'assistant de première configuration IA_Elite"; Flags: postinstall nowait skipifsilent

[Code]
var
  VAPage: TInputFileWizardPage;
  VAStatusLabel: TNewStaticText;

function DetectVoiceAttack(): string;
var
  SteamPath, Candidate: string;
begin
  Result := '';
  Candidate := 'C:\Program Files (x86)\Steam\steamapps\common\VoiceAttack\VoiceAttack.exe';
  if FileExists(Candidate) then begin Result := Candidate; Exit; end;

  Candidate := 'C:\Program Files\Steam\steamapps\common\VoiceAttack\VoiceAttack.exe';
  if FileExists(Candidate) then begin Result := Candidate; Exit; end;

  Candidate := 'C:\Program Files (x86)\VoiceAttack\VoiceAttack.exe';
  if FileExists(Candidate) then begin Result := Candidate; Exit; end;

  Candidate := 'C:\Program Files\VoiceAttack\VoiceAttack.exe';
  if FileExists(Candidate) then begin Result := Candidate; Exit; end;

  if RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', SteamPath) then
  begin
    StringChangeEx(SteamPath, '/', '\', True);
    Candidate := SteamPath + '\steamapps\common\VoiceAttack\VoiceAttack.exe';
    if FileExists(Candidate) then begin Result := Candidate; Exit; end;
  end;
end;

function IsValidVoiceAttack(const P: string): Boolean;
begin
  Result := FileExists(P) and (LowerCase(ExtractFileName(P)) = 'voiceattack.exe');
end;

function GetVoiceAttackPath(Param: string): string;
begin
  Result := VAPage.Values[0];
end;

procedure InitializeWizard();
var
  Detected: string;
begin
  VAPage := CreateInputFilePage(
    wpWelcome,
    'Vérification de VoiceAttack (prérequis v18)',
    'IA_Elite v18 nécessite VoiceAttack pour exécuter les commandes de votre vaisseau.',
    'Indiquez l''emplacement de VoiceAttack.exe si celui-ci n''a pas été détecté automatiquement.'
  );
  VAPage.Add(
    'Emplacement de VoiceAttack.exe :',
    'VoiceAttack (VoiceAttack.exe)|VoiceAttack.exe|Exécutables (*.exe)|*.exe',
    '.exe'
  );

  Detected := DetectVoiceAttack();
  VAPage.Values[0] := Detected;

  VAStatusLabel := TNewStaticText.Create(VAPage);
  VAStatusLabel.Parent := VAPage.Surface;
  VAStatusLabel.Left := 0;
  VAStatusLabel.Top := VAPage.Edits[0].Top + VAPage.Edits[0].Height + 14;
  VAStatusLabel.Width := VAPage.SurfaceWidth;
  VAStatusLabel.WordWrap := True;
  if Detected <> '' then
    VAStatusLabel.Caption := 'VoiceAttack a été détecté automatiquement sur votre PC. Vous pouvez cliquer sur Suivant.'
  else
    VAStatusLabel.Caption := 'ATTENTION : VoiceAttack.exe n''a pas été détecté automatiquement. Utilisez "Parcourir..." pour le localiser. IA_Elite v18 ne peut pas s''installer sans VoiceAttack.';
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  DirLow: string;
begin
  Result := True;

  if CurPageID = VAPage.ID then
  begin
    if not IsValidVoiceAttack(VAPage.Values[0]) then
    begin
      MsgBox(
        'VoiceAttack.exe est introuvable ou invalide.' + #13#10 + #13#10 +
        'IA_Elite v18 ne peut pas s''installer sans VoiceAttack.' + #13#10 +
        'Installez VoiceAttack (Steam ou site officiel) ou sélectionnez le bon fichier VoiceAttack.exe.',
        mbError, MB_OK
      );
      Result := False;
      Exit;
    end;
  end;

  if CurPageID = wpSelectDir then
  begin
    DirLow := LowerCase(WizardDirValue);
    if (Pos('\program files', DirLow) > 0) or (Pos('\windows', DirLow) > 0) then
    begin
      MsgBox(
        'Attention : ne choisissez pas "Program Files" ni un dossier système protégé.' + #13#10 + #13#10 +
        'IA_Elite doit impérativement être installé dans un dossier utilisateur (sans droits Administrateur) pour rester compatible avec DirectX et VoiceAttack.' + #13#10 +
        'Exemple recommandé : ' + ExpandConstant('{localappdata}\IA_Elite\app'),
        mbError, MB_OK
      );
      Result := False;
      Exit;
    end;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: string;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataDir := ExpandConstant('{localappdata}\IA_Elite\data');
    if DirExists(DataDir) then
    begin
      if MsgBox(
        'Souhaitez-vous également supprimer vos données personnelles IA_Elite (clés API, réglages, personnalités, journal de bord) dans :' + #13#10 +
        DataDir + #13#10 + #13#10 +
        '(Cliquez sur Non si vous prévoyez de réinstaller ou mettre à jour IA_Elite.)',
        mbConfirmation, MB_YESNO or MB_DEFBUTTON2
      ) = IDYES then
      begin
        DelTree(DataDir, True, True, True);
      end;
    end;
  end;
end;
