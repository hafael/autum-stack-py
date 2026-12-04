import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import BaseInput from '../components/ui/BaseInput.vue'

describe('BaseInput.vue', () => {
  it('renders label correctly', () => {
    const wrapper = mount(BaseInput, {
      props: {
        label: 'Username',
        modelValue: ''
      }
    })
    expect(wrapper.find('label').text()).toBe('Username')
  })

  it('updates modelValue on input', async () => {
    const wrapper = mount(BaseInput, {
      props: {
        modelValue: '',
        'onUpdate:modelValue': (e: string) => wrapper.setProps({ modelValue: e })
      }
    })
    const input = wrapper.find('input')
    await input.setValue('test')
    expect(wrapper.emitted('update:modelValue')?.[0]).toEqual(['test'])
  })

  it('shows error message when error prop is provided', () => {
    const wrapper = mount(BaseInput, {
      props: {
        modelValue: '',
        error: 'Invalid field'
      }
    })
    expect(wrapper.find('p').text()).toBe('Invalid field')
    expect(wrapper.find('input').classes()).toContain('border-red-500')
  })
})
