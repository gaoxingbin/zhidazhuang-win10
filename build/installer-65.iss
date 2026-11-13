#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-65 installer
#endif
#define AppVersion "65.0"
[Setup]
AppId={{81858065-6565-6565-8064-202611130065}
AppName=只打庄81858-65
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-65
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-65
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer65
OutputBaseFilename=ZhiDaZhuang81858-B-65-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-65.exe
[Files]
Source: "{#BuildRoot}\dist65\ZhiDaZhuang81858-B-65\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-65"; Filename: "{app}\ZhiDaZhuang81858-B-65.exe"
Name: "{autoprograms}\只打庄81858-65"; Filename: "{app}\ZhiDaZhuang81858-B-65.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-65.exe"; Description: "启动只打庄81858-65"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
