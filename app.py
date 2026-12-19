from flask import Flask, render_template_string, request, jsonify
from datetime import date
import calendar

app = Flask(__name__)

PAGE = r"""
<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Azul Fare Finder 2027</title>
<style>
:root{font-family:Arial,sans-serif;color:#18324b;background:#f3f7fb}
body{margin:0}.wrap{max-width:1000px;margin:32px auto;padding:0 16px}
header{background:#0756a5;color:white;padding:24px;border-radius:16px}
h1{margin:0 0 8px}.panel{background:white;padding:22px;border-radius:14px;margin:18px 0;box-shadow:0 2px 12px #1231}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
label{display:block;font-weight:bold;font-size:14px;margin-bottom:6px}
input,select{box-sizing:border-box;width:100%;padding:11px;border:1px solid #bdcad8;border-radius:8px;font-size:15px}
button{background:#0756a5;color:white;border:0;border-radius:9px;padding:13px 20px;font-size:16px;font-weight:bold;cursor:pointer}
.note{background:#fff8df;border-left:4px solid #d99b00;padding:13px;border-radius:7px;line-height:1.45}
.muted{color:#5d7185;font-size:14px;line-height:1.5}
#status{margin-top:14px;font-weight:bold}
</style>
</head>
<body><div class="wrap">
<header><h1>Azul Fare Finder 2027</h1><div>Pesquisa sob demanda de pacotes saindo de Confins (CNF)</div></header>
<section class="panel">
<h2>Configurar pesquisa</h2>
<form id="searchForm">
<div class="grid">
<div><label for="month">Mês de saída em 2027</label><select id="month" name="month">{% for n,nome in months %}<option value="{{n}}">{{nome}}</option>{% endfor %}</select></div>
<div><label for="adults">Adultos</label><input id="adults" name="adults" type="number" min="1" max="9" value="2"></div>
<div><label for="children">Crianças</label><input id="children" name="children" type="number" min="0" max="8" value="0"></div>
<div><label for="babies">Bebês</label><input id="babies" name="babies" type="number" min="0" max="4" value="0"></div>
<div><label for="rooms">Quartos</label><input id="rooms" name="rooms" type="number" min="1" max="8" value="1"></div>
</div>
<p class="muted">Origem configurada: CNF — Belo Horizonte/Confins. Destinos: todos os destinos que o portal público disponibilizar. Duração prevista: 7 noites.</p>
<div class="note"><strong>Importante:</strong> esta é a estrutura inicial hospedável. A conexão que consulta e confirma preços reais no portal Azul Viagens ainda precisa ser implementada e testada. O botão abaixo não inventa tarifas nem simula resultados.</div>
<p><button type="submit">Pesquisar agora</button></p>
<div id="status" role="status"></div>
</form>
</section>
<section class="panel"><h2>Resultados</h2><p class="muted" id="results">Nenhuma pesquisa realizada nesta sessão.</p></section>
<section class="panel"><h3>Portal oficial</h3><p><a href="https://www.azulviagens.com.br/" target="_blank" rel="noopener">Abrir Azul Viagens</a></p></section>
</div>
<script>
document.getElementById('searchForm').addEventListener('submit', async (e)=>{
 e.preventDefault();
 const status=document.getElementById('status');
 status.textContent='Preparando solicitação...';
 const data=Object.fromEntries(new FormData(e.target).entries());
 const response=await fetch('/pesquisar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 const result=await response.json();
 status.textContent=result.message;
 document.getElementById('results').textContent=result.detail;
});
</script></body></html>
"""

MONTHS = [(i, calendar.month_name[i]) for i in range(1,13)]
MONTHS_PT = ["", "Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"]
@app.get("/")
def home():
    return render_template_string(PAGE, months=[(i, MONTHS_PT[i]) for i in range(1,13)])

@app.post("/pesquisar")
def pesquisar():
    data = request.get_json(silent=True) or {}
    try:
        month = int(data.get("month", 1))
        adults = int(data.get("adults", 2))
        children = int(data.get("children", 0))
        babies = int(data.get("babies", 0))
        rooms = int(data.get("rooms", 1))
        if not 1 <= month <= 12 or adults < 1 or min(children, babies) < 0 or rooms < 1:
            raise ValueError()
    except (TypeError, ValueError):
        return jsonify(message="Confira os dados informados.", detail="Ajuste mês, hóspedes e quartos e tente novamente."), 400

    return jsonify(
        message="Configuração recebida. Consulta real ainda não está conectada.",
        detail=(f"Solicitação preparada: CNF, {MONTHS_PT[month]} de 2027, "
                f"{adults} adulto(s), {children} criança(s), {babies} bebê(s), "
                f"{rooms} quarto(s), 7 noites. Nenhum preço foi consultado ou estimado. "
                "Próxima etapa: implementar e validar o conector público da Azul Viagens.")
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port= int(os.environ.get("PORT", 5000)))
