import {describe,it,expect} from 'vitest'
import {query} from './api'
import {label,levels,categories} from './types'
describe('workspace helpers',()=>{
 it('encodes active filters',()=>{expect(query({model:'mock',category:'',start:'2026-01-01'})).toBe('?model=mock&start=2026-01-01');expect(query({model:''})).toBe('')})
 it('formats category labels',()=>{expect(label('multistep')).toBe('Multi-step');expect(label('expert')).toBe('Expert');expect(levels).toHaveLength(4);expect(categories).toHaveLength(6)})
})

