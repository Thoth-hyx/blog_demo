declare module 'vue-cropper' {
  import { DefineComponent } from 'vue'
  
  interface VueCropperMethods {
    getCroppedCanvas(options?: {
      width?: number
      height?: number
      minWidth?: number
      minHeight?: number
      maxWidth?: number
      maxHeight?: number
      fillColor?: string
      imageSmoothingEnabled?: boolean
      imageSmoothingQuality?: 'low' | 'medium' | 'high'
    }): HTMLCanvasElement
    clear(): void
    replace(url: string): void
    reset(): void
    destroy(): void
    move(offsetX: number, offsetY?: number): void
    moveTo(x: number, y?: number): void
    zoom(ratio: number): void
    zoomTo(ratio: number): void
    rotate(degree: number): void
    rotateTo(degree: number): void
    scale(scaleX: number, scaleY?: number): void
    scaleX(scaleX: number): void
    scaleY(scaleY: number): void
    getData(rounded?: boolean): object
    setData(data: object): void
    getContainerData(): object
    getImageData(): object
    getCanvasData(): object
    setCanvasData(data: object): void
    getCropBoxData(): object
    setCropBoxData(data: object): void
    getCroppedCanvas(): HTMLCanvasElement
    setAspectRatio(aspectRatio: number): void
    setDragMode(mode: 'crop' | 'move' | 'none'): void
    disable(): void
    enable(): void
  }
  
  interface VueCropperProps {
    src?: string
    alt?: string
    aspectRatio?: number
    viewMode?: 0 | 1 | 2 | 3
    preview?: string
    dragMode?: 'crop' | 'move' | 'none'
    responsive?: boolean
    restore?: boolean
    checkCrossOrigin?: boolean
    checkOrientation?: boolean
    modal?: boolean
    guides?: boolean
    center?: boolean
    highlight?: boolean
    background?: boolean
    autoCrop?: boolean
    autoCropArea?: number
    movable?: boolean
    rotatable?: boolean
    scalable?: boolean
    zoomable?: boolean
    zoomOnTouch?: boolean
    zoomOnWheel?: boolean
    wheelZoomRatio?: number
    cropBoxMovable?: boolean
    cropBoxResizable?: boolean
    toggleDragModeOnDblclick?: boolean
    minContainerWidth?: number
    minContainerHeight?: number
    minCanvasWidth?: number
    minCanvasHeight?: number
    minCropBoxWidth?: number
    minCropBoxHeight?: number
    ready?: () => void
    cropstart?: (e: Event) => void
    cropmove?: (e: Event) => void
    cropend?: (e: Event) => void
    crop?: (e: Event) => void
    zoom?: (e: Event) => void
  }
  
  const VueCropper: DefineComponent<VueCropperProps> & VueCropperMethods
  export default VueCropper
}
