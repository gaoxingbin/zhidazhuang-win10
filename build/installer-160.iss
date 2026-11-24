#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-160 installer
#endif
#define AppVersion "160.0"
[Setup]
AppId={{81858160-0160-4160-8160-202616080160
AppName=只打庄81858-160
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-160
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-160
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer160
OutputBaseFilename=ZhiDaZhuang81858-B-160-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-160.exe
[Files]
Source: "{#BuildRoot}\dist160\ZhiDaZhuang81858-B-160\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-160"; Filename: "{app}\ZhiDaZhuang81858-B-160.exe"
Name: "{autoprograms}\只打庄81858-160"; Filename: "{app}\ZhiDaZhuang81858-B-160.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-160.exe"; Description: "启动只打庄81858-160"; Flags: postinstall nowait skipifsilent
