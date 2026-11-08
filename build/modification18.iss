#ifndef BuildRoot
 #error BuildRoot required
#endif
#ifndef Direction
 #define Direction "B"
#endif
#if Direction == "P"
 #define EditionName "只打闲81858-B12"
 #define Identity "C27E8185-4858-4300-9523-202611083702"
#else
 #define EditionName "只打庄81858-37"
 #define Identity "C27E8185-4858-4300-9523-202611083701"
#endif
[Setup]
AppId={{{#Identity}}
AppName={#EditionName}
#if Direction == "P"
AppVersion=0.37
#else
AppVersion=0.37
#endif
#if Direction == "P"
DefaultDirName={localappdata}\Programs\81858-P-B12
#else
DefaultDirName={localappdata}\Programs\81858-B-37
#endif
UsePreviousAppDir=no
DefaultGroupName={#EditionName}
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename={#EditionName}-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\81858.exe
[Files]
Source: "{#BuildRoot}\dist\81858\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\{#EditionName}"; Filename: "{app}\81858.exe"
Name: "{autoprograms}\{#EditionName}"; Filename: "{app}\81858.exe"
[Run]
Filename: "{app}\81858.exe"; Description: "启动{#EditionName}"; Flags: postinstall nowait skipifsilent


