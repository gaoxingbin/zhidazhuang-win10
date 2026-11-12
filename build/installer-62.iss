#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-62 installer
#endif
#define AppVersion "62.0"
[Setup]
AppId={{81858062-6262-6262-8062-202611120062}
AppName=只打庄81858-62
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-62
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-62
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer62
OutputBaseFilename=ZhiDaZhuang81858-B-62-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-62.exe
[Files]
Source: "{#BuildRoot}\dist62\ZhiDaZhuang81858-B-62\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-62"; Filename: "{app}\ZhiDaZhuang81858-B-62.exe"
Name: "{autoprograms}\只打庄81858-62"; Filename: "{app}\ZhiDaZhuang81858-B-62.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-62.exe"; Description: "启动只打庄81858-62"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60 and -61 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 61-or-prior database into 62's independently locked profile.
