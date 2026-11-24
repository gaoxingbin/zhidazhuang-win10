#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-148 installer
#endif
#define AppVersion "148.0"
[Setup]
AppId={{81858148-0148-4148-8148-202614880148
AppName=只打庄81858-148
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-148
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-148
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer148
OutputBaseFilename=ZhiDaZhuang81858-B-148-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-148.exe
[Files]
Source: "{#BuildRoot}\dist148\ZhiDaZhuang81858-B-148\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-148"; Filename: "{app}\ZhiDaZhuang81858-B-148.exe"
Name: "{autoprograms}\只打庄81858-148"; Filename: "{app}\ZhiDaZhuang81858-B-148.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-148.exe"; Description: "启动只打庄81858-148"; Flags: postinstall nowait skipifsilent
