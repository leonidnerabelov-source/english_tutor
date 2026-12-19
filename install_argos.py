import argostranslate.package

print("Получаем список языковых моделей...")
argostranslate.package.update_package_index()

packages = argostranslate.package.get_available_packages()

package = next(
    p for p in packages
    if p.from_code == "en" and p.to_code == "ru"
)

print("Скачиваем модель...")
download_path = package.download()

print("Устанавливаем модель...")
argostranslate.package.install_from_path(download_path)

print("Модель English → Russian установлена!")