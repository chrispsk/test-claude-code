from app.main import greet


def test_greet_uses_the_name() -> None:
    assert greet("Chris") == "Hello, Chris!"


def test_greet_falls_back_to_world_when_blank() -> None:
    assert greet("   ") == "Hello, world!"
