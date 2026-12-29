
const API_BASE_URL = "";

async function fetchDashboardData() {
    try {
        await Promise.all([
            fetchSummary(),
            fetchCategoryAnalysis(),
            fetchTopProduct()
        ]);
    } catch (error) {
        console.error("Dashboard loading error:", error);
    }
}

// 1. Fetch overall sales summary
async function fetchSummary() {
    const response = await fetch(
        `${API_BASE_URL}/api/dashboard/summary`
    );

    if (!response.ok) {
        throw new Error("Failed to fetch summary");
    }

    const data = await response.json();

    document.getElementById("total-revenue").textContent =
        `Rs. ${Number(data.total_revenue).toLocaleString("en-IN")}`;

    document.getElementById("total-orders").textContent =
        Number(data.total_orders).toLocaleString("en-IN");

    document.getElementById("total-units").textContent =
        Number(data.total_units_sold).toLocaleString("en-IN");

    document.getElementById("average-order").textContent =
        `Rs. ${Number(data.average_order_value).toLocaleString("en-IN")}`;
}

// 2. Fetch category analysis
async function fetchCategoryAnalysis() {
    const response = await fetch(
        `${API_BASE_URL}/api/dashboard/category-analysis`
    );

    if (!response.ok) {
        throw new Error("Failed to fetch category analysis");
    }

    const data = await response.json();

    const container = document.getElementById("category-data");

    container.innerHTML = "";

    data.forEach(category => {
        const item = document.createElement("div");
        item.className = "category-item";

        const name = document.createElement("h3");
        name.textContent = category.category;

        const revenue = document.createElement("p");
        revenue.textContent =
            `Revenue: Rs. ${Number(category.total_revenue).toLocaleString("en-IN")}`;

        const orders = document.createElement("p");
        orders.textContent = `Orders: ${category.total_orders}`;

        const units = document.createElement("p");
        units.textContent = `Units Sold: ${category.total_units_sold}`;

        item.append(name, revenue, orders, units);
        container.appendChild(item);
    });
}

// 3. Fetch top performing product
async function fetchTopProduct() {
    const response = await fetch(
        `${API_BASE_URL}/api/dashboard/top-product`
    );

    if (!response.ok) {
        throw new Error("Failed to fetch top product");
    }

    const data = await response.json();

    const container = document.getElementById("top-product");

    container.innerHTML = `
        <h3>${data.product}</h3>
        <p>Revenue: Rs. ${Number(data.total_revenue).toLocaleString("en-IN")}</p>
    `;
}

// Load dashboard when page opens
fetchDashboardData();
