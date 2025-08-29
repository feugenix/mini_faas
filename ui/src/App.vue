<template>
  <div class="p-8 max-w-4xl mx-auto">
    <h1 class="text-3xl font-bold mb-6 text-blue-700">⚡ Mini-FaaS Dashboard</h1>

    <!-- Upload function -->
    <section class="mb-8 bg-white shadow rounded-xl p-6">
      <h2 class="text-xl font-semibold mb-4">Upload Function</h2>
      <textarea
        v-model="newFunction"
        rows="6"
        class="w-full border rounded-lg p-3 font-mono text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
      ></textarea>
      <button
        @click="uploadFunction"
        class="mt-3 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg shadow"
      >
        Upload
      </button>
      <p v-if="functionId" class="mt-3 text-green-600 font-medium">
        ✅ Registered function ID: {{ functionId }}
      </p>
    </section>

    <!-- Invoke function -->
    <section v-if="functionId" class="mb-8 bg-white shadow rounded-xl p-6">
      <h2 class="text-xl font-semibold mb-4">Invoke Function</h2>
      <textarea
        v-model="invokePayload"
        rows="4"
        class="w-full border rounded-lg p-3 font-mono text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
      ></textarea>
      <button
        @click="invokeFunction"
        class="mt-3 bg-purple-600 hover:bg-purple-700 text-white px-5 py-2 rounded-lg shadow"
      >
        Invoke
      </button>
      <p v-if="taskId" class="mt-3 text-green-600 font-medium">
        🚀 Task queued with ID: {{ taskId }}
      </p>
    </section>

    <!-- Fetch result -->
    <section v-if="taskId" class="mb-8 bg-white shadow rounded-xl p-6">
      <h2 class="text-xl font-semibold mb-4">Task Result</h2>
      <button
        @click="fetchResult"
        class="bg-green-600 hover:bg-green-700 text-white px-5 py-2 rounded-lg shadow"
      >
        Get Result
      </button>
      <pre class="mt-4 bg-gray-100 border rounded-lg p-3 text-sm overflow-x-auto">{{ result }}</pre>
    </section>

    <!-- Fetch logs -->
    <section v-if="functionId" class="mb-8 bg-white shadow rounded-xl p-6">
      <h2 class="text-xl font-semibold mb-4">Logs</h2>
      <button
        @click="fetchLogs"
        class="bg-gray-800 hover:bg-gray-900 text-white px-5 py-2 rounded-lg shadow"
      >
        Get Logs
      </button>
      <pre class="mt-4 bg-gray-100 border rounded-lg p-3 text-sm overflow-x-auto">{{ logs }}</pre>
    </section>
  </div>
</template>

<script setup>

import { ref } from 'vue'

const API_BASE = import.meta.env.VITE_API_BASE_URL

const newFunction = ref('def handler(event):\n    return {"message": f"Hello {event[\'name\']}"}')
const functionId = ref('')
const invokePayload = ref('{"name": "Alice"}')
const taskId = ref('')
const result = ref('')
const logs = ref('')

async function uploadFunction() {
  try {
    const res = await fetch(`${API_BASE}/api/functions/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: newFunction.value }),
    })
    if (!res.ok) throw new Error('Upload failed')
    const data = await res.json()
    functionId.value = data.id
  } catch (err) {
    alert(err.message)
  }
}

async function invokeFunction() {
  try {
    const res = await fetch(`${API_BASE}/api/invoke/${functionId.value}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: invokePayload.value,
    })
    if (!res.ok) throw new Error('Invoke failed')
    const data = await res.json()
    taskId.value = data.task_id
  } catch (err) {
    alert(err.message)
  }
}

async function fetchResult() {
  try {
    const res = await fetch(`${API_BASE}/api/results/${functionId.value}/${taskId.value}`)
    const data = await res.json()
    result.value = JSON.stringify(data, null, 2)
  } catch (err) {
    alert(err.message)
  }
}

async function fetchLogs() {
  try {
    const res = await fetch(`${API_BASE}/api/logs/${functionId.value}`)
    const data = await res.json()
    logs.value = JSON.stringify(data.logs, null, 2)
  } catch (err) {
    alert(err.message)
  }
}
</script>
