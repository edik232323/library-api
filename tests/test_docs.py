def test_schema(api_client):
    response = api_client.get('/api/v1/schema/')
    assert response.status_code == 200
    assert '/api/v1/books/' in response.data['paths']


def test_swagger_page(api_client):
    response = api_client.get('/api/v1/docs/')
    assert response.status_code == 200


def test_book_schema_has_nested_authors(api_client):
    schemas = api_client.get('/api/v1/schema/').data['components']['schemas']
    assert schemas['BookRead']['properties']['authors']['items'] == {'$ref': '#/components/schemas/Author'}
