import zipfile
from types import SimpleNamespace
from unittest import mock

import pytest
from fastapi import HTTPException

from services import image_service


@pytest.fixture
def image_store(tmp_path, monkeypatch):
    root = tmp_path / "images"
    root.mkdir()
    monkeypatch.setattr(image_service, "config", SimpleNamespace(images_dir=root))
    storage = mock.Mock()
    storage.get_bytes.side_effect = FileNotFoundError
    monkeypatch.setattr(image_service, "image_storage_service", storage)
    return root, storage


def test_zip_keeps_local_contents_and_deduplicates_archive_names(image_store):
    root, storage = image_store
    for rel, payload in [("a/photo.png", b"first"), ("b/photo.png", b"second"), ("photo_2.png", b"third")]:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)

    result = image_service.download_images_zip(["a/photo.png", "b/photo.png", "photo_2.png", "missing.png"])

    assert result.tell() == 0
    with zipfile.ZipFile(result) as archive:
        assert archive.namelist() == ["photo.png", "photo_2.png", "photo_2_2.png"]
        assert [archive.read(name) for name in archive.namelist()] == [b"first", b"second", b"third"]
    assert "a/photo.png" not in [call.args[0] for call in storage.get_bytes.call_args_list]


def test_zip_includes_remote_images_alongside_local_images(image_store):
    root, storage = image_store
    (root / "photo.png").write_bytes(b"local")
    storage.get_bytes.return_value = b"remote"
    storage.get_bytes.side_effect = None

    with zipfile.ZipFile(image_service.download_images_zip(["photo.png", "remote/photo.png"])) as archive:
        assert archive.read("photo.png") == b"local"
        assert archive.read("photo_2.png") == b"remote"
    storage.get_bytes.assert_called_once_with("remote/photo.png")


@pytest.mark.parametrize("paths", [[], ["missing.png"]])
def test_zip_returns_404_when_no_images_are_available(image_store, paths):
    with pytest.raises(HTTPException) as exc:
        image_service.download_images_zip(paths)
    assert exc.value.status_code == 404
    assert exc.value.detail == "no images found"


@pytest.mark.parametrize("path", ["../outside.png", "folder/../../outside.png", "..\\outside.png"])
def test_zip_rejects_parent_paths_before_reading_storage(image_store, path):
    _, storage = image_store
    with pytest.raises(HTTPException) as exc:
        image_service.download_images_zip([path])
    assert exc.value.status_code == 404
    storage.get_bytes.assert_not_called()


def test_zip_does_not_follow_symlinks_outside_image_directory(image_store):
    root, storage = image_store
    outside = root.parent / "outside.png"
    outside.write_bytes(b"outside")
    (root / "link.png").symlink_to(outside)
    with pytest.raises(HTTPException) as exc:
        image_service.download_images_zip(["link.png"])
    assert exc.value.status_code == 404
    storage.get_bytes.assert_not_called()
