#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-153 installer
#endif
#define AppVersion "153.0"
[Setup]
AppId={{81858153-0153-4153-8153-202615380153
AppName=只打庄81858-153
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-153
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-153
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer153
OutputBaseFilename=ZhiDaZhuang81858-B-153-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-153.exe
[Files]
Source: "{#BuildRoot}\dist153\ZhiDaZhuang81858-B-153\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-153"; Filename: "{app}\ZhiDaZhuang81858-B-153.exe"
Name: "{autoprograms}\只打庄81858-153"; Filename: "{app}\ZhiDaZhuang81858-B-153.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-153.exe"; Description: "启动只打庄81858-153"; Flags: postinstall nowait skipifsilent
