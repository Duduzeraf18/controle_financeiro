from fastapi import FastAPI

# Cria o servidor; as rotas serão penduradas nele
app = FastAPI(title="Controle Financeiro")

@app.get("/saude")
def saude()-> dict[str, str]:
    return {"status": "ok"}