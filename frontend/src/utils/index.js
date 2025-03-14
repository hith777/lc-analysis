/**
 * Format seconds into human-readable time string
 * @param {number} seconds - Time in seconds
 * @returns {string} Formatted time string (e.g., "1h 23m 45s")
 */
export const formatTime = (seconds) => {
  if (!seconds && seconds !== 0) return 'N/A'
  
  const hrs = Math.floor(seconds / 3600)
  const mins = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)

  if (hrs > 0) {
    return `${hrs}h ${mins}m ${secs}s`
  } else if (mins > 0) {
    return `${mins}m ${secs}s`
  } else {
    return `${secs}s`
  }
}

/**
 * Format concept type from snake_case to Title Case
 * @param {string} conceptType - Concept type in snake_case
 * @returns {string} Formatted concept type
 */
export const formatConceptType = (conceptType) => {
  if (!conceptType) return ''
  
  return conceptType
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

/**
 * Format pattern type from snake_case to Title Case
 * @param {string} patternType - Pattern type in snake_case
 * @returns {string} Formatted pattern type
 */
export const formatPatternType = (patternType) => {
  if (!patternType) return ''
  
  return patternType
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

/**
 * Get color for a given status
 * @param {string} status - Status string
 * @param {object} colorMap - Color mapping object
 * @param {string} defaultColor - Default color if status not found
 * @returns {string} Color value
 */
export const getStatusColor = (status, colorMap, defaultColor = '#666') => {
  if (!status) return defaultColor
  return colorMap[status.toLowerCase()] || defaultColor
}

/**
 * Truncate text to a maximum length
 * @param {string} text - Text to truncate
 * @param {number} maxLength - Maximum length
 * @returns {string} Truncated text with ellipsis if needed
 */
export const truncateText = (text, maxLength = 100) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

/**
 * Format a date string to a readable format
 * @param {string|Date} date - Date to format
 * @param {string} format - Format string (default: 'MMM dd, yyyy')
 * @returns {string} Formatted date string
 */
export const formatDate = (date, format = 'MMM dd, yyyy') => {
  if (!date) return 'N/A'
  
  try {
    const dateObj = typeof date === 'string' ? new Date(date) : date
    if (isNaN(dateObj.getTime())) return 'Invalid Date'
    
    // Simple date formatting (could use date-fns format function if imported)
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    const month = months[dateObj.getMonth()]
    const day = dateObj.getDate()
    const year = dateObj.getFullYear()
    const hours = dateObj.getHours().toString().padStart(2, '0')
    const minutes = dateObj.getMinutes().toString().padStart(2, '0')
    
    if (format.includes('HH:mm')) {
      return `${month} ${day}, ${year} ${hours}:${minutes}`
    }
    return `${month} ${day}, ${year}`
  } catch (error) {
    return 'Invalid Date'
  }
}

/**
 * Calculate percentage with rounding
 * @param {number} value - Current value
 * @param {number} total - Total value
 * @param {number} decimals - Number of decimal places
 * @returns {number} Percentage value
 */
export const calculatePercentage = (value, total, decimals = 1) => {
  if (!total || total === 0) return 0
  return ((value / total) * 100).toFixed(decimals)
}

/**
 * Debounce function to limit function calls
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 * @returns {Function} Debounced function
 */
export const debounce = (func, wait) => {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

