import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import AdminLayout from '../views/admin/AdminLayout.vue'

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(), // Deprecated
    removeListener: vi.fn(), // Deprecated
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})

// Mock Router
const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: { template: '<div>Home</div>' } },
    { path: '/admin', component: { template: '<div>Admin</div>' } },
    { path: '/admin/users', component: { template: '<div>Users</div>' } },
    { path: '/profile', component: { template: '<div>Profile</div>' } },
  ],
})

describe('AdminLayout.vue', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('renders sidebar branding correctly', async () => {
    router.push('/admin')
    await router.isReady()
    
    const wrapper = mount(AdminLayout, {
      global: {
        plugins: [router]
      }
    })
    
    const expectedProjectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
    expect(wrapper.text()).toContain(expectedProjectName)
    expect(wrapper.text()).toContain('Admin Panel')
  })

  it('shows user navigation items', async () => {
    router.push('/admin')
    await router.isReady()

    const wrapper = mount(AdminLayout, {
      global: {
        plugins: [router]
      }
    })
    
    expect(wrapper.find('nav').exists()).toBe(true)
    expect(wrapper.find('a[href="/admin"]').exists()).toBe(true)
  })
})
