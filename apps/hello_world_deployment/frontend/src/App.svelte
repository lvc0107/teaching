<script>
  import { onMount } from 'svelte'

  let helloData = null
  let pingData = null
  let healthData = null
  let dashboardData = null
  let loading = false
  let dashboardLoading = false
  let error = null
  let dashboardError = null

  const API_URL = '/api'

  onMount(async () => {
    await fetchHello()
  })

  async function fetchHello() {
    try {
      loading = true
      error = null
      const response = await fetch(`${API_URL}/`)
      const text = await response.text()
      if (!response.ok) throw new Error(`Failed to fetch hello: ${response.status}`)
      helloData = JSON.parse(text)
    } catch (err) {
      error = err.message
    } finally {
      loading = false
    }
  }

  async function fetchPing() {
    try {
      loading = true
      error = null
      const response = await fetch(`${API_URL}/ping`)
      if (!response.ok) throw new Error('Failed to fetch ping')
      pingData = await response.json()
    } catch (err) {
      error = err.message
    } finally {
      loading = false
    }
  }

  async function fetchHealth() {
    try {
      loading = true
      error = null
      const response = await fetch(`${API_URL}/health`)
      if (!response.ok) throw new Error('Failed to fetch health')
      healthData = await response.json()
    } catch (err) {
      error = err.message
    } finally {
      loading = false
    }
  }

  async function fetchDashboard() {
    try {
      dashboardLoading = true
      dashboardError = null
      const response = await fetch(`${API_URL}/aws/dashboard`)
      if (!response.ok) throw new Error(`Failed to fetch dashboard: ${response.status}`)
      dashboardData = await response.json()
    } catch (err) {
      dashboardError = err.message
    } finally {
      dashboardLoading = false
    }
  }

  function stateColor(state) {
    return state === 'running' ? '#22c55e' : state === 'stopped' ? '#ef4444' : '#f59e0b'
  }
</script>

<main>
  <h1>🚀 hello-deploy</h1>

  <!-- ── API Buttons ── -->
  <div class="container">
    <button on:click={fetchHello} disabled={loading}>
      {loading ? 'Loading...' : 'Get Hello'}
    </button>
    <button on:click={fetchPing} disabled={loading}>
      {loading ? 'Loading...' : 'Ping'}
    </button>
    <button on:click={fetchHealth} disabled={loading}>
      {loading ? 'Loading...' : 'Health Check'}
    </button>
    <button class="aws-btn" on:click={fetchDashboard} disabled={dashboardLoading}>
      {dashboardLoading ? 'Loading...' : '☁️ AWS Dashboard'}
    </button>
  </div>

  {#if error}
    <div class="error">❌ Error: {error}</div>
  {/if}

  {#if helloData}
    <div class="response">
      <h2>Hello Response:</h2>
      <pre>{JSON.stringify(helloData, null, 2)}</pre>
    </div>
  {/if}

  {#if pingData}
    <div class="response">
      <h2>Ping Response:</h2>
      <pre>{JSON.stringify(pingData, null, 2)}</pre>
    </div>
  {/if}

  {#if healthData}
    <div class="response">
      <h2>Health Check Response:</h2>
      <pre>{JSON.stringify(healthData, null, 2)}</pre>
    </div>
  {/if}

  <!-- ── AWS Dashboard ── -->
  {#if dashboardError}
    <div class="error">❌ Dashboard Error: {dashboardError}</div>
  {/if}

  {#if dashboardData}
    <div class="dashboard">
      <h2>☁️ AWS Dashboard</h2>

      <!-- Costs -->
      <div class="section">
        <h3>💰 Costs</h3>
        <div class="cards">
          <div class="card">
            <div class="card-label">Month to Date</div>
            <div class="card-value">${dashboardData.costs.month_to_date_usd.toFixed(4)}</div>
          </div>
          <div class="card">
            <div class="card-label">Yesterday</div>
            <div class="card-value">${dashboardData.costs.today_usd.toFixed(4)}</div>
          </div>
        </div>
      </div>

      <!-- EC2 -->
      <div class="section">
        <h3>🖥️ EC2 Instances ({dashboardData.ec2.length})</h3>
        {#if dashboardData.ec2.length === 0}
          <p class="empty">No instances found.</p>
        {:else}
          <table>
            <thead>
              <tr>
                <th>Instance ID</th>
                <th>State</th>
                <th>CPU %</th>
              </tr>
            </thead>
            <tbody>
              {#each dashboardData.ec2 as instance}
                <tr>
                  <td><code>{instance.instance_id}</code></td>
                  <td>
                    <span class="badge" style="background:{stateColor(instance.state)}">
                      {instance.state}
                    </span>
                  </td>
                  <td>{instance.cpu_percent != null ? instance.cpu_percent + '%' : '—'}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        {/if}
      </div>

      <!-- ECR -->
      <div class="section">
        <h3>📦 ECR Repositories ({dashboardData.ecr.length})</h3>
        {#if dashboardData.ecr.length === 0}
          <p class="empty">No repositories found.</p>
        {:else}
          <table>
            <thead>
              <tr>
                <th>Repository</th>
                <th>Images</th>
              </tr>
            </thead>
            <tbody>
              {#each dashboardData.ecr as repo}
                <tr>
                  <td><code>{repo.repository_name}</code></td>
                  <td>{repo.image_count}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        {/if}
      </div>

    </div>
  {/if}
</main>

<style>
  :global(body) {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    margin: 0;
    padding: 20px;
    background: #f5f5f5;
  }

  main {
    max-width: 900px;
    margin: 0 auto;
    background: white;
    padding: 30px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  h1 { color: #333; text-align: center; margin-bottom: 30px; }
  h2 { color: #555; margin-top: 20px; }
  h3 { color: #444; margin: 0 0 12px; }

  .container {
    display: flex;
    gap: 10px;
    margin-bottom: 30px;
    flex-wrap: wrap;
    justify-content: center;
  }

  button {
    padding: 10px 20px;
    background: #007bff;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 14px;
    transition: background 0.3s;
  }

  button:hover:not(:disabled) { background: #0056b3; }
  button:disabled { background: #ccc; cursor: not-allowed; }

  .aws-btn { background: #f90; color: #111; }
  .aws-btn:hover:not(:disabled) { background: #e68200; }

  .error {
    background: #f8d7da;
    color: #721c24;
    padding: 12px;
    border-radius: 5px;
    margin-bottom: 20px;
    border: 1px solid #f5c6cb;
  }

  .response {
    background: #f8f9fa;
    padding: 15px;
    border-radius: 5px;
    border-left: 4px solid #007bff;
    margin-bottom: 20px;
  }

  pre {
    background: #e9ecef;
    padding: 10px;
    border-radius: 5px;
    overflow-x: auto;
    font-size: 13px;
  }

  /* Dashboard */
  .dashboard {
    border-top: 2px solid #f90;
    padding-top: 20px;
    margin-top: 20px;
  }

  .dashboard h2 { color: #e68200; }

  .section {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 16px;
  }

  .cards {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }

  .card {
    background: white;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    padding: 16px 24px;
    min-width: 140px;
    text-align: center;
  }

  .card-label {
    font-size: 12px;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
  }

  .card-value {
    font-size: 24px;
    font-weight: 700;
    color: #333;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }

  th {
    text-align: left;
    padding: 8px 12px;
    background: #e9ecef;
    font-weight: 600;
    color: #555;
  }

  td {
    padding: 8px 12px;
    border-bottom: 1px solid #dee2e6;
  }

  tr:last-child td { border-bottom: none; }

  code {
    font-family: monospace;
    font-size: 12px;
    background: #e9ecef;
    padding: 2px 6px;
    border-radius: 3px;
  }

  .badge {
    display: inline-block;
    color: white;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .empty {
    color: #888;
    font-style: italic;
    margin: 0;
  }
</style>