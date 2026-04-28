import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px
from datetime import datetime
import re

st.set_page_config(
    page_title="MyFinance Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded" 
)


st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    .metric-card {
        background-color: #1E1E1E;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #333;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    </style>
    """, unsafe_allow_html=True)

# Conexão com DB
current_dir = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(current_dir, '..', 'database', 'finance_data.db')

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    
    df['amount'] = pd.to_numeric(df['amount'])
    
   
    df['transaction_date'] = pd.to_datetime(df['transaction_date'], format='%d/%m/%Y', errors='coerce')
    
    return df

#Main app
def main():
    
    st.sidebar.title("Filtros")

    df = load_data()
    
    if df.empty:
        st.warning("Nenhum dado encontrado no banco de dados.")
        st.stop()

    # Limpeza e privacidade
    def clean_description(text):
        if not isinstance(text, str):
            return text
        
        text = text.upper()
        
        # 1. PIX
        if "TRANSFERÊNCIA" in text:
            if "RECEBIDA" in text:
                 return "Transferência Recebida"
            
            if "ENVIADA" in text or "PIX" in text:
                 return "Transferência Enviada (Pix)"
            return "Transferência Bancária"
            
        # 2.Boletos
        if "PAGAMENTO DE BOLETO" in text:
            return "Pagamento de Boleto"
            
        # 3.Compras no débito
        if "COMPRA NO DÉBITO" in text:
            parts = text.split("-")
            if len(parts) > 1:
                return parts[1].strip()
            return text.replace("COMPRA NO DÉBITO", "").strip()

        # 4.Remove info de parcelas com regex
        text = re.sub(r'\s-\sPARCELA\s\d+/\d+', '', text)
        
        return text.strip()

    df['description'] = df['description'].apply(clean_description)


    df['month_key'] = df['transaction_date'].dt.strftime('%Y-%m')
    
   # Melhor do que usar locale para carregar em português, independente do sistema operacional 
    month_map = {
        'January': 'Janeiro', 'February': 'Fevereiro', 'March': 'Março', 'April': 'Abril',
        'May': 'Maio', 'June': 'Junho', 'July': 'Julho', 'August': 'Agosto',
        'September': 'Setembro', 'October': 'Outubro', 'November': 'Novembro', 'December': 'Dezembro'
    }
    
    df['month_name_en'] = df['transaction_date'].dt.strftime('%B')
    df['year'] = df['transaction_date'].dt.strftime('%Y')
    df['month_label'] = df['month_name_en'].map(month_map) + " " + df['year']
    
    available_months = df[['month_key', 'month_label']].drop_duplicates().sort_values('month_key', ascending=False)
    
    month_options = ["Todos Disponíveis"] + available_months['month_label'].tolist()
    
    selected_month_label = st.sidebar.selectbox(
        "Selecione o Mês",
        options=month_options,
        index=1 if len(month_options) > 1 else 0 
    )

    # Divisão dos dados......

    # 1 -> Dados globais (Todo o período) -> 'df'
    # 2 -> Dados filtrados por mês -> 'month_df'
    
    if selected_month_label and selected_month_label != "Todos Disponíveis":
        selected_month_key = available_months[available_months['month_label'] == selected_month_label]['month_key'].values[0]
        month_df = df[df['month_key'] == selected_month_key].copy()
        month_name_display = selected_month_label
    else:
        month_df = df.copy()
        month_name_display = "Todo o Período"

    # Período completo
    all_expenses_df = df[df['amount'] < 0].copy()
    all_expenses_df['abs_amount'] = all_expenses_df['amount'].abs()
    
    income_categories = ['Salário', 'Rendimentos', 'Investimentos']
    all_income_df = df[
        (df['amount'] > 0) & 
        (
            df['description'].str.contains("Transferência recebida", case=False, na=False) |
            df['category'].isin(income_categories)
        )
    ]
    
    global_total_expenses = all_expenses_df['abs_amount'].sum()
    global_total_income = all_income_df['amount'].sum()

    # Período mensal
    month_expenses_df = month_df[month_df['amount'] < 0].copy()
    month_expenses_df['abs_amount'] = month_expenses_df['amount'].abs()
    
    month_income_df = month_df[
        (month_df['amount'] > 0) & 
        (
            month_df['description'].str.contains("Transferência recebida", case=False, na=False) |
            month_df['category'].isin(income_categories)
        )
    ]
    
    month_total_expenses = month_expenses_df['abs_amount'].sum()
    month_total_income = month_income_df['amount'].sum()

    #PRINCIPAL
    st.title("MyFinance Dashboard")
    st.markdown("---")

    #Métricas
    st.subheader("Totais Gerais (Todo o Período)")
    col1, col2 = st.columns(2)
    col1.metric("Receita Total", f"R$ {global_total_income:,.2f}")
    col2.metric("Despesa Total", f"R$ {global_total_expenses:,.2f}")

    st.subheader(f"Totais ({month_name_display})")
    col3, col4 = st.columns(2)
    col3.metric("Receita", f"R$ {month_total_income:,.2f}")
    col4.metric("Despesas", f"R$ {month_total_expenses:,.2f}")
    
    st.markdown("---")

    # Gráficos
    st.markdown("### Detalhamento de Gastos")
    
   
    unique_categories = sorted([c for c in df['category'].unique() if c is not None and str(c) != 'nan'])
   
    raw_colors = (
        px.colors.qualitative.Bold + 
        px.colors.qualitative.Prism + 
        px.colors.qualitative.Vivid + 
        px.colors.qualitative.Dark24
    )
   
    custom_colors = list(dict.fromkeys(raw_colors))
    color_map = {cat: custom_colors[i % len(custom_colors)] for i, cat in enumerate(unique_categories)}
    
   
    chart_col1, chart_col2, legend_col = st.columns([1.5, 1.5, 0.8])

    with legend_col:
        st.markdown("**Destacar Categoria**")
        highlight_otpions = ["Nenhuma"] + list(unique_categories)
        highlight_cat = st.selectbox(
            "Selecione para Destacar:",
            highlight_otpions,
            label_visibility="collapsed",
            index=0
        )

    def create_pie_chart(df_in, title, color_map_ref, highlight=None):
        if df_in.empty:
            return None
            
        by_category = df_in.groupby('category')['abs_amount'].sum().reset_index()
        by_category = by_category.sort_values(by='abs_amount', ascending=False)
        
     
        pull_values = [0.15 if cat == highlight else 0.0 for cat in by_category['category']]
        
        fig = px.pie(
            by_category,
            names='category',
            values='abs_amount',
            color='category', 
            hole=0.6,
            color_discrete_map=color_map_ref
        )
        fig.update_layout(
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117",
            font_color="#FAFAFA",
            showlegend=False,
            margin=dict(t=40, b=0, l=0, r=0),
            title=dict(text=title, x=0.5, font=dict(size=18))
        )
        fig.update_traces(
            textposition='inside', 
            textinfo='percent',
            pull=pull_values 
        )
        return fig

    #Global (Todo o período)
    with chart_col1:
        fig1 = create_pie_chart(all_expenses_df, "Todo o Período", color_map, highlight_cat)
        if fig1:
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("Sem dados globais.")

    # Mês
    with chart_col2:
        month_title = selected_month_label if selected_month_label else "Mensal"
        fig2 = create_pie_chart(month_expenses_df, month_title, color_map, highlight_cat)
        if fig2:
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Sem dados neste mês.", icon="ℹ️")

    # Legenda
    with legend_col:
        st.markdown("---")
        st.markdown("**Legenda**")
        for cat in unique_categories:
            color = color_map[cat]
        
            border_style = "border: 2px solid white;" if cat == highlight_cat else ""
            opacity = "1.0" if (highlight_cat == "Nenhuma" or cat == highlight_cat) else "0.4"
            
            st.markdown(
                f"""
                <div style="display: flex; align-items: center; margin-bottom: 8px; opacity: {opacity};">
                    <div style="width: 14px; height: 14px; background-color: {color}; border-radius: 3px; margin-right: 10px; {border_style}"></div>
                    <span style="font-size: 14px; font-weight: 500;">{cat}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("---")

   
    st.markdown("### Análise Detalhada")
    
    res_col1, res_col2 = st.columns([2, 1])
    
    #Top locais de maior gasto
    with res_col1:
        st.subheader("Top Estabelecimentos (por Valor)")
        if not month_expenses_df.empty:
          
          
            merchant_df = month_expenses_df.copy()
            merchant_df['merchant'] = merchant_df['description'].str.strip().str.upper()
            
            top_merchants = merchant_df.groupby(['merchant', 'category']).agg(
                total_spent=('abs_amount', 'sum'),
                count=('merchant', 'count')
            ).reset_index()
            
            top_merchants = top_merchants.sort_values(by='total_spent', ascending=False).head(10)
            
            fig_bar = px.bar(
                top_merchants,
                x='total_spent',
                y='merchant',
                color='category', 
                orientation='h',
                text_auto='.2s',
                color_discrete_map=color_map, 
                hover_data=['count'] 
            )
            fig_bar.update_layout(
                paper_bgcolor="#0E1117",
                plot_bgcolor="#0E1117",
                font_color="#FAFAFA",
                showlegend=False,
                margin=dict(t=0, b=0, l=0, r=0),
                yaxis=dict(autorange="reversed") 
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Nenhuma transação para analisar.")

    #Receitas vs Despesas
    with res_col2:
        st.subheader("Receita vs. Despesas")
        if not month_df.empty:
            comparison_df = pd.DataFrame({
                'Type': ['Receita', 'Despesas'],
                'Amount': [month_total_income, month_total_expenses],
                'Color': ['#4CAF50', '#F44336'] # Verde, vermelho
            })
            
            fig_comp = px.bar(
                comparison_df,
                x='Type',
                y='Amount',
                color='Type',
                color_discrete_map={'Receita': '#4CAF50', 'Despesas': '#F44336'},
                text_auto='.2s'
            )
            fig_comp.update_layout(
                paper_bgcolor="#0E1117",
                plot_bgcolor="#0E1117",
                font_color="#FAFAFA",
                showlegend=False,
                margin=dict(t=0, b=0, l=0, r=0)
            )
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.info("Sem dados.")

    # Lista de transações
    st.subheader(f"Transações ({month_name_display})")
    
    display_cols = ['transaction_date', 'description', 'amount', 'category', 'source']
    
    table_df = month_df[display_cols].sort_values(by='transaction_date', ascending=False).copy()
    table_df['transaction_date'] = table_df['transaction_date'].dt.strftime('%d/%m/%Y')
    
    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    # Linha do tempo histórica
    st.markdown("### Evolução Histórica")
    
    # Precisa de dados globais
    if not df.empty:
        history_df = df.copy()
        
        # Receita
        income_categories = ['Salário', 'Rendimentos', 'Investimentos']
        hist_income = history_df[
            (history_df['amount'] > 0) & 
            (
                history_df['description'].str.contains("Transferência recebida", case=False, na=False) |
                history_df['category'].isin(income_categories)
            )
        ].groupby('month_key')['amount'].sum()
        
        # Despesas
        hist_expenses = history_df[history_df['amount'] < 0].copy()
        hist_expenses['abs_amount'] = hist_expenses['amount'].abs()
        hist_expenses_grp = hist_expenses.groupby('month_key')['abs_amount'].sum()
        
        # Combina
        timeline_df = pd.DataFrame({
            'Receita': hist_income,
            'Despesas': hist_expenses_grp
        }).fillna(0).reset_index()
        
        # organiza para o Plotly
        timeline_melted = timeline_df.melt(id_vars='month_key', value_vars=['Receita', 'Despesas'], var_name='Tipo', value_name='Valor')
        
        fig_trend = px.line(
            timeline_melted,
            x='month_key',
            y='Valor',
            color='Tipo',
            markers=True,
            text='Valor', 
            color_discrete_map={'Receita': '#4CAF50', 'Despesas': '#F44336'}, # Verde/Vermelho
        )
        fig_trend.update_traces(textposition="bottom right")
        fig_trend.update_layout(
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117",
            font_color="#FAFAFA",
            margin=dict(t=10, b=0, l=0, r=0),
            xaxis_title="Mês",
            yaxis_title="Valor (R$)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_trend, use_container_width=True)

if __name__ == "__main__":
    main()
