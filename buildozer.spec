[app]

title = WeakNews-V1.0
package.name = weaknews
package.domain = com.weaknews.v1

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,js,css,json
source.include_dirs = www

version = 1.0
requirements = python3,kivy,pyjnius,android

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE

android.api = 34
android.minapi = 24
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
