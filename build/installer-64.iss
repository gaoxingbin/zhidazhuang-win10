#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-64 installer
#endif
#define AppVersion "64.0"
[Setup]
AppId={{81858064-6464-6464-8064-202611130064}
AppName=只打庄81858-64
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-64
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-64
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer64
OutputBaseFilename=ZhiDaZhuang81858-B-64-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-64.exe
[Files]
Source: "{#BuildRoot}\dist64\ZhiDaZhuang81858-B-64\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-64"; Filename: "{app}\ZhiDaZhuang81858-B-64.exe"
Name: "{autoprograms}\只打庄81858-64"; Filename: "{app}\ZhiDaZhuang81858-B-64.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-64.exe"; Description: "启动只打庄81858-64"; Flags: postinstall nowait skipifsilent
; Completely new application identity, binary name and installation directory.
; The original -59, -60, -61 -62 and -63 executables, databases, backups and shortcuts are never replaced.
; On first launch the Python startup_transfer makes a verified *copy* of the newest
; same-direction 63-or-prior database into 64's independently locked profile.
