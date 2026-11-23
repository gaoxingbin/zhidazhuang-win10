#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-137 installer
#endif
#define AppVersion "137.0"
[Setup]
AppId={{81858137-0137-4137-8137-202613780137
AppName=只打庄81858-137
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-137
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-137
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer137
OutputBaseFilename=ZhiDaZhuang81858-B-137-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-137.exe
[Files]
Source: "{#BuildRoot}\dist137\ZhiDaZhuang81858-B-137\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-137"; Filename: "{app}\ZhiDaZhuang81858-B-137.exe"
Name: "{autoprograms}\只打庄81858-137"; Filename: "{app}\ZhiDaZhuang81858-B-137.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-137.exe"; Description: "启动只打庄81858-137"; Flags: postinstall nowait skipifsilent
