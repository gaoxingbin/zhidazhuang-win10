#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-63 installer
#endif
#define AppVersion "63.0"
[Setup]
AppId={{81858063-6363-6363-8063-202611120063}
AppName=只打庄81858-63
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-63
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-63
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer63
OutputBaseFilename=ZhiDaZhuang81858-B-63-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-63.exe
[Files]
Source: "{#BuildRoot}\dist63\ZhiDaZhuang81858-B-63\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-63"; Filename: "{app}\ZhiDaZhuang81858-B-63.exe"
Name: "{autoprograms}\只打庄81858-63"; Filename: "{app}\ZhiDaZhuang81858-B-63.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-63.exe"; Description: "启动只打庄81858-63"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 and -62 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 62-or-prior database into 63's independently locked profile.
