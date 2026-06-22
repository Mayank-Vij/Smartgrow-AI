/* ==========================
   LOAD CHART
========================== */

async function loadChart(ticker) {

    const chartDiv =
        document.getElementById("chart");

    chartDiv.innerHTML = `
        <div class="chart-loading">
            Loading ${ticker} chart...
        </div>
    `;

    try {

        const response =
            await fetch(
                API +
                "/market/candlestick/" +
                ticker
            );

        if (!response.ok) {

            throw new Error(
                "Chart API Error"
            );

        }

        const chart =
            await response.json();

        if (chart.error) {

            throw new Error(
                chart.error
            );

        }

        const layout = {

            ...chart.layout,

            paper_bgcolor:
                "#0B1220",

            plot_bgcolor:
                "#0B1220",

            font: {

                color:
                    "#F8FAFC",

                family:
                    "Inter"

            },

            margin: {

                l: 60,
                r: 30,
                t: 50,
                b: 50

            },

            xaxis: {

                ...chart.layout?.xaxis,

                gridcolor:
                    "rgba(255,255,255,.05)",

                zeroline:
                    false

            },

            yaxis: {

                ...chart.layout?.yaxis,

                gridcolor:
                    "rgba(255,255,255,.05)",

                zeroline:
                    false

            },

            hovermode:
                "x unified",

            showlegend:
                true

        };

        const config = {

            responsive:
                true,

            displaylogo:
                false,

            modeBarButtonsToRemove: [

                "lasso2d",
                "select2d",
                "autoScale2d"

            ]

        };

        Plotly.purge(
            "chart"
        );

        Plotly.newPlot(

            "chart",

            chart.data,

            layout,

            config

        );

    } catch (err) {

        console.error(
            "Chart Error:",
            err
        );

        chartDiv.innerHTML = `

        <div class="chart-error">

            Failed to load chart

            <br><br>

            <small>
            ${err.message}
            </small>

        </div>

        `;

        showToast(

            "Chart unavailable",

            "error"

        );
    }
}