import io, base64
import matplotlib.pyplot as plt
import pandas as pd
def df_to_bar_png(df: pd.DataFrame, x: str, y: str) -> str:
    fig, ax = plt.subplots()
    ax.bar(df[x].astype(str), df[y])
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(f"{y} por {x}")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode('ascii')
