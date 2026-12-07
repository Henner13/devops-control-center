import pytest

from app.services.validators import validate_package_name


@pytest.mark.parametrize("name", ["nginx", "python3-pip", "libstdc++6"])
def test_nombres_validos(name):
    assert validate_package_name(name) == name


@pytest.mark.parametrize("name", ["nginx; rm -rf /", "nginx\n", "-y", "Nginx", "a" * 101,""])
def test_nombres_invalidos(name):
    with pytest.raises(ValueError):
        validate_package_name(name)