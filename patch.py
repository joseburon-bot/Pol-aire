import re, pathlib, shutil
root = pathlib.Path('.')
jdir = root/'android/app/src/main/java/com/azzura/polaire'
jdir.mkdir(parents=True, exist_ok=True)
shutil.copy('NmeaNetPlugin.java', jdir/'NmeaNetPlugin.java')
shutil.copy('MainActivity.java', jdir/'MainActivity.java')

mf = root/'android/app/src/main/AndroidManifest.xml'
t = mf.read_text()
perms = ['android.permission.INTERNET','android.permission.ACCESS_NETWORK_STATE','android.permission.ACCESS_WIFI_STATE',
         'android.permission.CHANGE_WIFI_MULTICAST_STATE','android.permission.ACCESS_FINE_LOCATION','android.permission.ACCESS_COARSE_LOCATION',
         'android.permission.WAKE_LOCK']
for p in perms:
    if p not in t:
        t = t.replace('</manifest>', '    <uses-permission android:name="%s" />\n</manifest>' % p)
mf.write_text(t)

# Also force the activity name if needed
t = mf.read_text()
if 'com.azzura.polaire.MainActivity' not in t:
    t = t.replace('com.getcapacitor.BridgeActivity', 'com.azzura.polaire.MainActivity')
    mf.write_text(t)

gf = root/'android/app/build.gradle'
g = gf.read_text()
block = """
    signingConfigs {
        debug {
            storeFile file('../../skipper.keystore')
            storePassword 'skipper123'
            keyAlias 'skipper'
            keyPassword 'skipper123'
            storeType 'pkcs12'
        }
    }
"""
if 'signingConfigs' not in g:
    g = re.sub(r'(\nandroid\s*\{)', lambda m: m.group(1) + block, g, count=1)
    gf.write_text(g)
# Icone de l'application (fichier icon.png a la racine du depot)
res = root/'android/app/src/main/res'
(res/'drawable-nodpi').mkdir(parents=True, exist_ok=True)
(res/'drawable-anydpi-v26').mkdir(parents=True, exist_ok=True)
shutil.copy('icon.png', res/'drawable-nodpi/azzura_img.png')
shutil.copy('icon.png', res/'drawable-nodpi/ic_azzura.png')
(res/'drawable-anydpi-v26/ic_azzura.xml').write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@drawable/azzura_img" />\n'
    '    <foreground android:drawable="@android:color/transparent" />\n'
    '</adaptive-icon>\n')
t = mf.read_text()
t = re.sub(r'android:icon="[^"]*"', 'android:icon="@drawable/ic_azzura"', t)
t = re.sub(r'android:roundIcon="[^"]*"', 'android:roundIcon="@drawable/ic_azzura"', t)
assert '@drawable/ic_azzura' in t, 'icone non appliquee'
mf.write_text(t)
print('patch ok')
