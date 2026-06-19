from content_shield import Content, ContentShield

def test_upload_content():
    content_shield = ContentShield()
    content = Content("Example Title", "John Doe", "Example text")
    result = content_shield.upload_content(content)
    assert result["author"] == "John Doe"
    assert result["license"] == "CC BY-SA 4.0"

def test_get_copyright_info():
    content_shield = ContentShield()
    content = Content("Example Title", "John Doe", "Example text")
    content_shield.upload_content(content)
    result = content_shield.get_copyright_info("Example Title")
    assert result["author"] == "John Doe"
    assert result["license"] == "CC BY-SA 4.0"

def test_get_copyright_info_not_found():
    content_shield = ContentShield()
    result = content_shield.get_copyright_info("Not Found")
    assert result == {}
