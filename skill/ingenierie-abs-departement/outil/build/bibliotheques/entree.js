import * as docx from 'docx';
import PptxGenJS from 'pptxgenjs';
import JSZip from 'jszip';
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, VerticalAlign, ShadingType, LevelFormat, HeadingLevel, Footer, PageNumber, PageOrientation, Bookmark, InternalHyperlink, TableLayoutType, SectionType, PageBreak } = docx;
window.BIB = { docx: { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, VerticalAlign, ShadingType, LevelFormat, HeadingLevel, Footer, PageNumber, PageOrientation, Bookmark, InternalHyperlink, TableLayoutType, SectionType, PageBreak }, PptxGenJS, JSZip };
