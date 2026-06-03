import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import statsmodels.api as sm
from scipy.stats import norm

# Configuración principal de la página
st.set_page_config(page_title="Mi Portal Web", page_icon="🚀", layout="wide")

# Título de la aplicación centrado con HTML
st.markdown("""
    <h1 style='text-align: center;'>PORTAL WEB PARA LA OPTIMIZACIÓN DE COMPRAS</h1>
    <p style='text-align: center;'>BIENVENIDOS A EL PORTAL WEB.</p>
""", unsafe_allow_html=True)

# Menú lateral
st.sidebar.header("Menú")

# 1. Inicializamos la "memoria" para recordar la página actual
if 'seccion' not in st.session_state:
    st.session_state.seccion = "Inicio"

# 2. Creamos los botones en forma de cuadro ocupando todo el ancho
if st.sidebar.button("Inicio", use_container_width=True):
    st.session_state.seccion = "Inicio"
if st.sidebar.button("Ingreso de Datos", use_container_width=True):
    st.session_state.seccion = "Ingreso de Datos"
if st.sidebar.button("Simulación de Datos", use_container_width=True):
    st.session_state.seccion = "Simulación de Datos"
if st.sidebar.button("Predicción de demanda", use_container_width=True):
    st.session_state.seccion = "Predicción de demanda"
if st.sidebar.button("Optimización de Compras", use_container_width=True):
    st.session_state.seccion = "Optimización de Compras"
if st.sidebar.button("Plan de Compra", use_container_width=True):
    st.session_state.seccion = "Plan de Compra"

seccion = st.session_state.seccion

if seccion == "Inicio":
    st.subheader("Portal")
    st.write("Este portal está diseñado para ayudarte a optimizar y predecir tus compras.")
    st.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71", caption="Análisis, Optimización, Predicción, Simulación")
elif seccion == "Ingreso de Datos":
    st.subheader("Ingreso de Datos")
    st.write("Aquí puedes añadir los datos de tus compras, en formatos correspondientes.")
    
    # Widget para subir archivos, limitado a CSV y Excel (con un emoji de + sugerido)
    archivo_subido = st.file_uploader("Sube tu archivo de datos ➕", type=["csv", "xlsx", "xls"])
    
    if archivo_subido is not None:
        # Leemos el archivo dependiendo de su extensión usando pandas
        try:
            if archivo_subido.name.endswith('.csv'):
                # Intentamos leer con punto y coma primero (formato del simulador y Excel en español)
                df = pd.read_csv(archivo_subido, sep=';')
                if len(df.columns) == 1: # Si solo detecta 1 columna, significa que el separador era una coma
                    archivo_subido.seek(0) # Regresamos el "cursor" de lectura al inicio del archivo
                    df = pd.read_csv(archivo_subido, sep=',')
            else:
                df = pd.read_excel(archivo_subido)
            
            # Corrige los tipos de datos para evitar que enteros se vean como decimales (.000)
            df = df.convert_dtypes()

            st.write("### Asignación de Variables (Mapeo de Columnas)")
            st.info("Por favor, indica qué columna de tu archivo corresponde a cada dato requerido por el sistema.")

            columnas_archivo = df.columns.tolist()

            st.write("#### 1. Variables Obligatorias")
            col1, col2, col3 = st.columns(3)
            with col1:
                col_fecha = st.selectbox("Selecciona la columna para **Fecha** 📅", options=columnas_archivo)
            with col2:
                col_producto = st.selectbox("Selecciona la columna para **Producto** 📦", options=columnas_archivo)
            with col3:
                col_demanda = st.selectbox("Selecciona la columna para **Demanda** 🔢", options=columnas_archivo)

            # Botón para confirmar la selección
            if st.button("Confirmar y Guardar Datos", type="primary"):
                if len(set([col_fecha, col_producto, col_demanda])) < 3:
                    st.error("❌ Por favor, selecciona una columna diferente para cada variable obligatoria.")
                else:
                    df_estandarizado = pd.DataFrame()
                    
                    # Asignar variables obligatorias
                    df_estandarizado["Fecha"] = df[col_fecha]
                    df_estandarizado["Producto"] = df[col_producto]
                    df_estandarizado["Demanda"] = df[col_demanda]
                    
                    # Aseguramos que la demanda sea un número para poder multiplicar
                    df_estandarizado["Demanda"] = pd.to_numeric(df_estandarizado["Demanda"], errors="coerce")
                    
                    st.session_state.df = df_estandarizado
                    st.success("¡Archivo mapeado y guardado exitosamente! ✅")
                    st.write("Vista previa de los datos estandarizados:")
                    st.dataframe(df_estandarizado)
        except Exception as e:
            st.error(f"Ocurrió un error al procesar el archivo: {e}")
elif seccion == "Simulación de Datos":
    st.subheader("Simulación de Datos")
    st.write("Genera datos ficticios de compras y demanda para probar el sistema sin necesidad de subir un archivo real.")
    
    # Interfaz para los parámetros de la simulación
    col1, col2 = st.columns(2)
    with col1:
        num_productos = st.number_input("Cantidad de Productos distintos", min_value=1, max_value=1000, value=5)
        fecha_inicio = st.date_input("Fecha de inicio de los datos")
    with col2:
        dias_simulacion = st.number_input("Cantidad de Días a simular", min_value=365, max_value=1095, value=365)
        rango_cantidades = st.slider("Rango de demanda diaria por producto", 0, 500, (10, 100))
        
    if st.button("Generar Simulación", type="primary"):
        # 1. Generar fechas y nombres de productos base
        fechas = pd.date_range(start=fecha_inicio, periods=dias_simulacion, freq='D')
        productos = [f"Producto_{i+1}" for i in range(int(num_productos))]
        
        # 2. Construir los datos históricos (Combinamos cada fecha con cada producto)
        datos = []
        for fecha in fechas:
            for producto in productos:
                demanda = np.random.randint(rango_cantidades[0], rango_cantidades[1] + 1)
                
                fila = {"Fecha": fecha, "Producto": producto, "Demanda": demanda}
                
                datos.append(fila)
                
        # 4. Convertimos a DataFrame y guardamos temporalmente
        df_simulado = pd.DataFrame(datos)
        st.session_state.df_simulado_temp = df_simulado 
        
        st.success("¡Datos simulados generados correctamente!")
        st.dataframe(df_simulado)
        
    # 4. Acciones si ya existen datos simulados en memoria
    if 'df_simulado_temp' in st.session_state:
        st.write("### ¿Qué deseas hacer con estos datos?")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Usar estos datos en la aplicación ✅"):
                st.session_state.df = st.session_state.df_simulado_temp
                st.success("¡Datos inyectados al sistema! Ve a 'Predicción de demanda' para verlos.")
        with col_b:
            # Preparamos el archivo CSV (legible por Excel) para descarga con separador de punto y coma
            csv = st.session_state.df_simulado_temp.to_csv(index=False, sep=';').encode('utf-8-sig')
            st.download_button(label="Descargar archivo Excel (CSV) 📥", data=csv, file_name='simulacion_datos.csv', mime='text/csv')

elif seccion == "Predicción de demanda":
    st.subheader("Predicción de demanda")
    st.write("Aquí puedes predecir la demanda futura de tus productos utilizando modelos estadísticos (Statsmodels).")

    if 'df' in st.session_state:
        st.write("Datos cargados listos para analizar:")
        st.dataframe(st.session_state.df.head())
        
        df_grafico = st.session_state.df.copy()
        if 'Fecha' in df_grafico.columns:
            try:
                df_grafico['Fecha'] = pd.to_datetime(df_grafico['Fecha'], errors='coerce')
            except Exception:
                pass
        
        st.write("### 📈 Análisis y Modelo de Predicción")
        
        # Selección de un único producto para modelar la serie de tiempo limpia
        if 'Producto' in df_grafico.columns:
            lista_productos = df_grafico['Producto'].unique().tolist()
            producto_seleccionado = st.selectbox("Selecciona un producto para pronosticar su demanda:", options=lista_productos)
            df_filtrado = df_grafico[df_grafico['Producto'] == producto_seleccionado]
        else:
            df_filtrado = df_grafico
            producto_seleccionado = "Global"

        if 'Fecha' in df_filtrado.columns and 'Demanda' in df_filtrado.columns:
            # Agrupar y preparar serie de tiempo (frecuencia diaria)
            df_ts = df_filtrado.groupby('Fecha')['Demanda'].sum().reset_index()
            df_ts = df_ts.dropna(subset=['Fecha', 'Demanda']).sort_values('Fecha')
            df_ts.set_index('Fecha', inplace=True)
            df_ts = df_ts.resample('D').sum().fillna(0)
            
            if len(df_ts) > 10:
                st.write("#### 📊 Tarjetas de Desempeño y Control (Backtesting)")
                
                # --- Backtesting para extraer métricas de WAPE y FVA ---
                actuals = df_ts['Demanda']
                # Pronóstico ingenuo (Naive): la demanda de hoy es igual a la de ayer
                naive_forecast = actuals.shift(1).fillna(actuals.mean())
                error_naive = np.abs(actuals - naive_forecast).sum()
                wape_naive = error_naive / actuals.sum() if actuals.sum() != 0 else 0
                
                # Ajuste del Modelo ARIMA sobre la historia para extraer errores
                modelo_base = sm.tsa.ARIMA(df_ts['Demanda'], order=(5, 1, 0))
                resultados_base = modelo_base.fit()
                fitted_arima = resultados_base.fittedvalues
                error_arima = np.abs(actuals - fitted_arima).sum()
                wape_arima = error_arima / actuals.sum() if actuals.sum() != 0 else 0
                
                # FVA: Forecast Value Added vs Naive
                fva_pct = ((wape_naive - wape_arima) / wape_naive * 100) if wape_naive > 0 else 0
                
                col_m1, col_m2 = st.columns(2)
                col_m1.metric("Error Ponderado del Modelo (WAPE)", f"{wape_arima*100:.1f}%", f"{-wape_arima*100:.1f}% Error", delta_color="inverse")
                
                fva_msg = f"Mejora predictiva: {fva_pct:.1f}%" if fva_pct > 0 else "Sin mejora frente a modelo empírico"
                col_m2.metric("Forecast Value Added (FVA)", f"{fva_pct:.1f}% vs Naive", fva_msg, delta_color="normal" if fva_pct > 0 else "off")

                st.write("#### ⚙️ Parámetros del Pronóstico")
                col_p1, col_p2 = st.columns(2)
                with col_p1:
                    dias_proyeccion = st.slider("Horizonte de pronóstico (Días a futuro):", 7, 365, 30)
                with col_p2:
                    nivel_confianza = st.selectbox("Nivel de Confianza (Área sombreada):", [0.80, 0.90, 0.95], index=2, format_func=lambda x: f"{int(x*100)}%")

                with st.spinner("Calculando pronóstico con Statsmodels..."):
                    try:
                        # Modelo ARIMA a futuro
                        resultados = resultados_base # Ya ajustado en el backtesting
                        
                        pronostico = resultados.get_forecast(steps=dias_proyeccion)
                        pred_mean = pronostico.predicted_mean
                        pred_ci = pronostico.conf_int(alpha=1 - nivel_confianza)
                        
                        # Conectar el último punto histórico al inicio del pronóstico para evitar cortes en el gráfico
                        ultimo_historico = df_ts.iloc[-1:]
                        pred_mean = pd.concat([ultimo_historico['Demanda'], pred_mean])
                        
                        # --- Construcción del gráfico interactivo con Plotly ---
                        fig = go.Figure()
                        
                        # 1. Curva de demanda histórica
                        fig.add_trace(go.Scatter(
                            x=df_ts.index, 
                            y=df_ts['Demanda'],
                            mode='lines',
                            name='Demanda Histórica Real',
                            line=dict(color='#1f77b4', width=2)
                        ))
                        
                        # 2. Área de incertidumbre (Intervalos de confianza)
                        fig.add_trace(go.Scatter(
                            x=pred_ci.index.tolist() + pred_ci.index[::-1].tolist(),
                            y=pred_ci.iloc[:, 1].tolist() + pred_ci.iloc[:, 0].tolist()[::-1],
                            fill='toself',
                            fillcolor='rgba(255, 127, 14, 0.2)', # Naranja translúcido
                            line=dict(color='rgba(255,255,255,0)'),
                            hoverinfo="skip",
                            showlegend=True,
                            name=f'Incertidumbre ({int(nivel_confianza*100)}%)'
                        ))
                        
                        # 3. Curva del pronóstico futuro
                        fig.add_trace(go.Scatter(
                            x=pred_mean.index, 
                            y=pred_mean,
                            mode='lines',
                            name='Pronóstico Futuro',
                            line=dict(color='#ff7f0e', width=2.5, dash='dash')
                        ))
                        
                        fig.update_layout(
                            title=f"Proyección de Demanda - {producto_seleccionado}",
                            xaxis_title="Fecha",
                            yaxis_title="Demanda (Unidades)",
                            hovermode="x unified",
                            template="plotly_white",
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # --- 2. Descomposición Visual de la Serie ---
                        with st.expander("🔍 Descomposición Visual de la Serie (Caja Blanca)"):
                            st.markdown("Entiende de dónde salen los números. El modelo separa el comportamiento histórico en 3 componentes físicos:")
                            try:
                                # Utilizamos period=7 para asumir estacionalidad semanal en datos diarios
                                descomposicion = sm.tsa.seasonal_decompose(df_ts['Demanda'], model='additive', period=7)
                                
                                fig_dec = go.Figure()
                                fig_dec.add_trace(go.Scatter(x=df_ts.index, y=descomposicion.trend, mode='lines', name='Tendencia (Macro)', line=dict(color='#1f77b4')))
                                fig_dec.add_trace(go.Scatter(x=df_ts.index, y=descomposicion.seasonal, mode='lines', name='Estacionalidad (Ciclos)', line=dict(color='#2ca02c')))
                                fig_dec.add_trace(go.Scatter(x=df_ts.index, y=descomposicion.resid, mode='markers', name='Nivel (Ruido/Eventos)', line=dict(color='#d62728')))
                                
                                fig_dec.update_layout(title="Tendencia, Estacionalidad y Nivel", height=500, hovermode="x unified", template="plotly_white")
                                st.plotly_chart(fig_dec, use_container_width=True)
                            except Exception:
                                st.warning("Se requieren más de 14 días históricos para graficar la descomposición semanal.")

                        # --- 4. El "Pase de Estafeta" al Motor de Optimización ---
                        st.divider()
                        st.write("### 🚀 Fase Física: Optimización y Plan de Compras")
                        st.write("Utiliza el vector matemático pronosticado arriba como insumo para calcular los requerimientos exactos de abastecimiento y stock óptimo.")
                        
                        if st.button("Calcular Plan de Compra Óptimo", type="primary"):
                            st.success(f"¡Vector inyectado! Plan calculado para los próximos {dias_proyeccion} días.")
                            
                            # Generar tabla base interactiva para pasar al siguiente módulo
                            df_plan = pd.DataFrame({
                                "Fecha_Acción": pred_mean.index,
                                "Demanda_Proyectada": np.maximum(0, np.round(pred_mean.values, 0)),
                                "Stock_Inicial (Simulado)": [0] * len(pred_mean),
                                "Sugerencia_Pedido": np.maximum(0, np.round(pred_mean.values, 0)) # Base matemática inicial
                            })
                            
                            # Guardamos las variables en memoria para la Optimización de Inventarios
                            st.session_state.pred_mean = pred_mean
                            st.session_state.df_ts = df_ts
                            
                            st.write("📊 **Tabla de Acción Generada (Exportable y Editable)**")
                            st.data_editor(df_plan, use_container_width=True, hide_index=True)
                            
                    except Exception as e:
                        st.error(f"Error al calcular el modelo estadístico: {e}")
                        st.info("Asegúrate de que los datos tengan suficiente variabilidad.")
            else:
                st.warning("No hay suficientes datos históricos (mínimo 10 días) para realizar un pronóstico confiable con statsmodels.")
        else:
            st.error("Los datos cargados no contienen las columnas 'Fecha' y 'Demanda' necesarias para la proyección.")
    else:
        st.warning("Por favor, carga un archivo de datos en la sección 'Ingreso de Datos' primero.")
elif seccion == "Optimización de Compras":
    st.subheader("Optimización de Compras")
    st.write("Configuración del Motor Algorítmico de Control de Inventario.")
    
    if 'pred_mean' in st.session_state and 'df_ts' in st.session_state:
        st.info("✅ Vector de Demanda Pronosticada recibido exitosamente del motor predictivo.")
        
        # 1. Variables Operativas del Reabastecimiento (Inputs descritos en tu marco teórico)
        st.write("### ⚙️ Parametrización de Variables Endógenas de Optimización")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            costo_orden = st.number_input("Costo de Preparación u Orden ($)", value=50.0, help="Costo fijo administrativo y logístico al emitir una orden a un proveedor.")
            inventario_inicial = st.number_input("Inventario Inicial (Unidades)", value=100, help="Nivel de stock disponible al comienzo de la simulación.")
        with col2:
            costo_almacenamiento = st.number_input("Costo de Almacenamiento ($/unidad/año)", value=12.0, help="Penaliza el exceso de stock (costo de oportunidad, seguros).")
            lead_time = st.number_input("Tiempo de Entrega / Lead Time (Días)", min_value=1, value=5, help="Intervalo cronológico desde la emisión de la orden hasta la disponibilidad física.")
        with col3:
            nivel_servicio = st.slider("Nivel de Servicio (%)", min_value=50, max_value=99, value=95, help="Porcentaje deseado para amortiguar el error de pronóstico.")
        
        if st.button("Ejecutar Motor de Optimización", type="primary"):
            pred_mean = st.session_state.pred_mean
            df_ts = st.session_state.df_ts
            
            # Cálculos del Motor Matemático (Basado en políticas s, Q)
            demanda_diaria_promedio = pred_mean.mean()
            demanda_anualizada = demanda_diaria_promedio * 365
            
            # 1. Cantidad a Comprar (Fórmula de Volumen de Orden Económico - EOQ)
            if costo_almacenamiento > 0:
                eoq = np.sqrt((2 * demanda_anualizada * costo_orden) / costo_almacenamiento)
            else:
                eoq = 0
                
            # 2. Stock de Seguridad y Punto de Reorden (ROP)
            z = norm.ppf(nivel_servicio / 100.0)
            std_demanda = df_ts['Demanda'].std()
            
            # Control para series con varianza cero
            if pd.isna(std_demanda) or std_demanda == 0:
                std_demanda = demanda_diaria_promedio * 0.1 
                
            stock_seguridad = z * std_demanda * np.sqrt(lead_time)
            rop = (demanda_diaria_promedio * lead_time) + stock_seguridad
            
            # 3. Nivel Máximo Operativo
            nivel_maximo = stock_seguridad + eoq
            
            # Guardamos los parámetros calculados para simular el plan de compra
            st.session_state.parametros_opt = {
                "eoq": eoq,
                "rop": rop,
                "stock_seguridad": stock_seguridad,
                "nivel_maximo": nivel_maximo,
                "inventario_inicial": inventario_inicial,
                "lead_time": lead_time
            }
            
            st.divider()
            st.write("### 📊 Resultados Algorítmicos (Salidas del Sistema)")
            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Cantidad a Comprar", f"{int(eoq)} unds", "Volumen exacto")
            c2.metric("Punto de Reorden (ROP)", f"{int(rop)} unds", "Gatillo condicional")
            c3.metric("Stock de Seguridad", f"{int(stock_seguridad)} unds", f"Al {nivel_servicio}% de Conf.")
            c4.metric("Nivel Máximo", f"{int(nivel_maximo)} unds", "Tope Espacial")
            
            st.success("¡Optimización calculada! Dirígete a la sección 'Plan de Compra' para visualizar la simulación temporal.")
            
    else:
        st.warning("⚠️ Primero debes generar el Vector de Demanda en la sección 'Predicción de demanda'.")
elif seccion == "Plan de Compra":
    st.subheader("Plan de Compra")
    st.write("Simulación cronológica del reabastecimiento y aplicación de Juicio Experto (Human Override).")
    
    if 'parametros_opt' in st.session_state and 'pred_mean' in st.session_state:
        p = st.session_state.parametros_opt
        pred_mean = st.session_state.pred_mean
        
        fechas = pred_mean.index
        demanda = pred_mean.values
        
        inventario = p['inventario_inicial']
        pedidos_transito = []
        hist_inv = []
        hist_ped = []
        
        # Bucle de Simulación de la Cadena de Suministro diaria
        for i, d in enumerate(demanda):
            # 1. Ingresar pedidos que cumplen su Lead Time hoy
            llegadas = [ped['cant'] for ped in pedidos_transito if ped['llegada'] == i]
            inventario += sum(llegadas)
            pedidos_transito = [ped for ped in pedidos_transito if ped['llegada'] != i]
            
            # 2. Consumir la Demanda Proyectada
            inventario -= d
            
            # 3. Revisión del inventario vs Punto de Reorden (ROP)
            inv_posicional = inventario + sum(ped['cant'] for ped in pedidos_transito)
            pedido_hoy = 0
            
            if inv_posicional <= p['rop']:
                pedido_hoy = int(p['eoq'])
                pedidos_transito.append({'cant': pedido_hoy, 'llegada': i + int(p['lead_time'])})
                
            hist_inv.append(inventario)
            hist_ped.append(pedido_hoy)
            
        df_simulacion = pd.DataFrame({
            "Fecha": fechas,
            "Demanda_Pronosticada": np.round(demanda, 0),
            "Nivel_Inventario": np.round(hist_inv, 0),
            "Pedido_Algorítmico": hist_ped,
            "Pedido_Modificado_Humano": hist_ped # Columna base para el Human Override
        })
        
        # Gráfico Interactivo de la Simulación
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_simulacion['Fecha'], y=df_simulacion['Nivel_Inventario'], mode='lines', name='Inventario Real (Simulado)', line=dict(color='#1f77b4', width=2.5)))
        fig.add_trace(go.Scatter(x=df_simulacion['Fecha'], y=[p['rop']]*len(df_simulacion), mode='lines', name='ROP (Umbral Gatillo)', line=dict(color='#d62728', dash='dash')))
        fig.add_trace(go.Scatter(x=df_simulacion['Fecha'], y=[p['stock_seguridad']]*len(df_simulacion), mode='lines', name='Stock de Seguridad', line=dict(color='#ff7f0e', dash='dot')))
        fig.update_layout(title="Simulación de Inventario Futuro", xaxis_title="Fecha", yaxis_title="Unidades", template="plotly_white")
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        st.write("### 🧑‍💻 Evaluación FVA: Algoritmo vs Intuición (Human Override)")
        st.write("Edita la columna **'Pedido_Modificado_Humano'** si tu juicio empírico o conocimiento del mercado sugiere diferir u omitir la orden recomendada por el modelo algorítmico. Esto sentaría las bases para auditar tu FVA frente a la decisión aséptica de la máquina.")
        
        st.data_editor(df_simulacion, use_container_width=True, hide_index=True)
        
    else:
        st.warning("⚠️ Debes configurar primero las variables operativas en la sección 'Optimización de Compras'.")