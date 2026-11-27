from api.services.llm_service import cliente

modelos = cliente.models.list()

for modelo in modelos.data:
    print(modelo.id)
