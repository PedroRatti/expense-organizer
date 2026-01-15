import argparse
from pathlib import Path

from .io import load_inputs, save_outputs
from .clean import normalize_columns, normalize_values
from .categorize import apply_categories
from .validate import validate_rows
from .charts import plot_category_spend
from .dashboard import render_dashboard
from .metadata import RunTimer, build_run_metadata, write_run_metadata

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Arquivo ou pasta a ser lido(CSV/XLSX)")
    ap.add_argument("--output", default="outputs", help="Pasta de saída")
    ap.add_argument("--config", default="config/categories.yml", help="Regras de categoria (YAML)")
    ap.add_argument("--skip-chart", action="store_true", help="Não gerar gráfico de gastos por categoria")
    ap.add_argument("--skip-dashboard", action="store_true", help="Não gerar dashboard HTML")
    
    args = ap.parse_args()
    timer = RunTimer.start()

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_inputs(args.input)
    df = normalize_columns(df)
    df = normalize_values(df)

    df = apply_categories(df, args.config)
    report_md = validate_rows(df)

    # salvar planilha limpa + relatório
    paths = save_outputs(df, report_md, out_dir)

    # gráficos e dashboard
    chart_path = None
    if not args.skip_chart:
        chart_path = plot_category_spend(df, out_dir / "gastos_por_categoria.png")
       
    dash_path = None
    if not args.skip_dashboard:
        dash_path = render_dashboard(df, report_md, chart_path, out_dir)
        
    meta = build_run_metadata(
        df=df,
        args=args,
        out_dir=out_dir,
        paths=paths,
        chart_path=chart_path,
        dash_path=dash_path,
        timer=timer,
    )
    run_path = write_run_metadata(meta, out_dir)

    print("OK")
    print("Clean file:", paths["clean_xlsx"])
    print("Report:", paths["report_md"])
    if chart_path:
        print("Chart:", chart_path)
    if dash_path:
        print("Dashboard:", dash_path)
    print("Metadata:", run_path)

if __name__ == "__main__":
    main()
