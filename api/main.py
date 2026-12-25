from fastapi import FastAPI

import lancamentos

# Cria o servidor; as rotas serão penduradas nele
app = FastAPI(title="Controle Financeiro")
app.include_router(lancamentos.router)

@app.get("/saude")
def saude()-> dict[str, str]:
    return {"status": "ok"}
