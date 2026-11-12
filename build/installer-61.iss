#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-61 installer
#endif
#define AppVersion "61.0"
[Setup]
AppId={{81858061-6161-6161-8061-202611120061}
AppName=只打庄81858-61
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-61
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-61
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer61
OutputBaseFilename=ZhiDaZhuang81858-B-61-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-61.exe
[Files]
Source: "{#BuildRoot}\dist61\ZhiDaZhuang81858-B-61\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-61"; Filename: "{app}\ZhiDaZhuang81858-B-61.exe"
Name: "{autoprograms}\只打庄81858-61"; Filename: "{app}\ZhiDaZhuang81858-B-61.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-61.exe"; Description: "启动只打庄81858-61"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59 and -60 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 60-or-prior database into 61's independently locked profile.
