#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-60 installer
#endif
#define AppVersion "60.0"
[Setup]
AppId={{81858060-6060-6060-8060-202611120060}
AppName=只打庄81858-60
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-60
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-60
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer60
OutputBaseFilename=ZhiDaZhuang81858-B-60-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-60.exe
[Files]
Source: "{#BuildRoot}\dist60\ZhiDaZhuang81858-B-60\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-60"; Filename: "{app}\ZhiDaZhuang81858-B-60.exe"
Name: "{autoprograms}\只打庄81858-60"; Filename: "{app}\ZhiDaZhuang81858-B-60.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-60.exe"; Description: "启动只打庄81858-60"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59 executable, database, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction prior database into 60's independently locked profile.
