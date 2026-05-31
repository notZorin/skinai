$git = "C:\Program Files\Git\cmd\git.exe"
& $git config --global user.name "notZorin"
& $git config --global user.email "notZorin@users.noreply.github.com"
& $git init
& $git add .
& $git commit -m "Initial commit: SkinAI Platform with login and VGG16 model integration"
& $git branch -M main
& $git remote add origin https://github.com/notZorin/skinai.git
if ($LASTEXITCODE -ne 0) {
    & $git remote set-url origin https://github.com/notZorin/skinai.git
}
& $git push -u origin main
