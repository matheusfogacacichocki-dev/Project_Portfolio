// Defining the trigger that starts the program

const calculateButton = document.getElementById("calculate-btn")

// Attaching an event listener to the button
calculateButton.addEventListener('click', async function() {

    //Gets data from html imputs
    //parsFloat converts string to float
    //  market
    const price_stock_t0 = parseFloat(document.getElementById("stock-price").value);
    const r = parseFloat(document.getElementById("risk-free-rate").value);
    //  option
    const option_k = parseFloat(document.getElementById("strike-price").value);
    const T = parseFloat(document.getElementById("maturity").value);
    //  model
    const p = parseFloat(document.getElementById("up-probability").value);
    const u = parseFloat(document.getElementById("up-factor").value);
    const d = parseFloat(document.getElementById("down-factor").value);
    const Total_time_steps = parseFloat(document.getElementById("Total-time-steps").value);
    // string data from dropdown
    const option_type = document.getElementById("option-type").value;
    const option_kind = document.getElementById("option-kind").value;

    // Packing the data into a JS object
    const requestData = {
        stock_price_t0: price_stock_t0, 
        risk_free_rate: r,
        strike: option_k,
        maturity: T,
        up_prob: p,
        up_factor: u,
        down_factor: d,
        Total_time_steps: Total_time_steps,
        option_type: option_type,
        option_kind: option_kind
    };
    console.table(requestData);
    //Sending the data to the Python backend using fetch API
    try {
        const response = await fetch("https://binomial-options-api.onrender.com/api/calculate-tree", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData) // Translates the JS object to a JSON string
        });
        // NÃO SEI O Q TA ACONTECENDO SÓ TESTANDO

        // 8. Wait for Python to send the calculated tree back
        const result = await response.json();
        console.log("Python returned:", result);

        // --- UPGRADED PLOTTING LOGIC START ---

        const treeData = result.tree_data;
        
        // 1. Arrays for the red dots (Nodes)
        const nodeX = [];
        const nodeY = [];

        // 2. Arrays for the connecting lines (Paths)
        const lineX = [];
        const lineY = [];

        // 3. Extract coordinates for both nodes and lines
        for (let t = 0; t < treeData.length; t++) {
            let pricesAtT = treeData[t];
            
            for (let i = 0; i < pricesAtT.length; i++) {
                // Record the dot's position
                nodeX.push(t);
                nodeY.push(pricesAtT[i]);

                // If we are not in the very last column, calculate the lines pointing forward
                if (t < treeData.length - 1) {
                    let currentX = t;
                    let currentY = pricesAtT[i];
                    
                    let nextX = t + 1;
                    let upY = treeData[t+1][i];       // The price if the stock goes up
                    let downY = treeData[t+1][i+1];   // The price if the stock goes down

                    // Draw line to the UP node, then lift the pen (null)
                    lineX.push(currentX, nextX, null);
                    lineY.push(currentY, upY, null);

                    // Draw line to the DOWN node, then lift the pen (null)
                    lineX.push(currentX, nextX, null);
                    lineY.push(currentY, downY, null);
                }
            }
        }

        // 4. Define the visual style for the lines
        const lineTrace = {
            x: lineX,
            y: lineY,
            mode: 'lines',
            type: 'scatter',
            line: { color: 'rgba(255, 255, 255, 0.2)', width: 2 }, // Semi-transparent white
            hoverinfo: 'none', // Disables hover text on the lines themselves
            name: 'Paths'
        };

        // 5. Define the visual style for the nodes
        const nodeTrace = {
            x: nodeX,
            y: nodeY,
            mode: 'markers',
            type: 'scatter',
            marker: { color: '#ff4d4d', size: 8 },
            name: 'Price Node'
        };

        // 6. The Layout 
        const layout = {
            title: 'Binomial Option Price Tree',
            plot_bgcolor: '#1e1e1e',
            paper_bgcolor: '#1e1e1e',
            font: { color: 'white' },
            xaxis: { title: 'Time Steps', dtick: 1, gridcolor: '#444444' },
            yaxis: { title: 'Option Price', gridcolor: '#444444' },
            showlegend: false // Hides the legend to save space
        };

        // 7. Command Plotly to draw both traces (Lines first, so they stay behind the dots)
        Plotly.newPlot('graph-container', [lineTrace, nodeTrace], layout);

        // --- UPGRADED PLOTTING LOGIC END ---

    } catch (error) {
        console.error("Network error. Is the Python server running?", error);
    }



});
