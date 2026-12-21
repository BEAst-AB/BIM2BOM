<?xml version="1.0" encoding="UTF-8"?>
<!--
    IFC to Peppol Catalogue XSLT Transformation
    
    This stylesheet transforms IFC XML files (exported from Revit or other BIM tools)
    into Peppol BIS Catalogue format with BIP (BIM In Production) property mapping.
    
    Version: 2.4
    Date: 2026-12-21
    XSLT Version: 2.0
    
    Input: IFC XML file with IFC building elements (IfcWall, IfcDoor, IfcWindow, IfcSlab, 
           IfcBeam, IfcColumn, etc.) and BIP property sets
    Output: Peppol Catalogue (UBL 2.1) with cac:AdditionalItemProperty for BIP properties
    
    Change Log:
    - v2.4 (2026-12-21): Steg 2, guide 5.4 and 5.6. GlobalId replaces CDEGuid: AdditionalItemProperty with
                         cbc:ID = bSDD URI .../class/[IfcClass]/prop/Attributes/GlobalId (schemeID bSDD,
                         schemeDataURI = IFC 4.3 dictionary). Harmony properties carry their bSDD class property
                         URI .../class/[IfcClass]/prop/Pset_[Class]Common/[Property] in cbc:ID. OrderableUnit is
                         H87 (piece): every catalogue line is one model object. BIP properties keep NameCode
                         SE:BIP-koder (national pset name).
    - v2.3 (2026-12-18): Steg 2, IFC 4.3. Reads the standard carriers when the BIP pset does not have them:
                         Item/Name = type name (IfcTypeObject.Name), Pset_[Class]Common (instance first, then
                         type) gives IsExternal, FireRating, AcousticRating, ThermalTransmittance (D55) and
                         LoadBearing as AdditionalItemProperty, SE:BSAB IfcClassificationReference and
                         PredefinedType give CommodityClassification (listID ZZZ), OverallWidth/OverallHeight
                         give Dimension WD/HT. Only Status NEW is ordered (lines with another Status are skipped).
                         IfcConvert does not write classifications or enumerated values: run_pipeline.py adds
                         them to the XML first (IfcClassificationReference children, NominalValue on
                         IfcPropertyEnumeratedValue). For older IFC files the BIP output is unchanged; the standard
                         properties, PredefinedType and Item/Name (type name) are added there too when present.
    - v2.2 (2026-11-03): Steg 2. AuthoringToolId now comes from IfcElement/@Tag (Revit ElementId),
                         CDEGuid stays the IFC GlobalId. BSABe is read as BSAB code when 'BSAB 96'
                         is missing. The transitional aliases 'type name id' and 'BSAB 96' are not
                         repeated as AdditionalItemProperty when TypeID/BSABe exist in the same pset.
                         SellersItemIdentification added (PEPPOL-T19-R012). cac:Item children are written in UBL 2.1 sequence (Keyword before BrandName;
                         AdditionalItemProperty, ManufacturerParty, ItemInstance last).
    - v2.1 (2025-10-29): Added MMI filter - only processes IFC elements with MMI >= 375
                         in BIP property set (Model Maturity Index filtering)
    - v2.0 (2025-10-29): Made stylesheet generic to process all IFC element types,
                         not just walls. Renamed parameter from wallElement to ifcElement
                         for clarity.
    - v1.0 (2025-10-28): Initial version for IfcWall elements only
-->
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns="urn:oasis:names:specification:ubl:schema:xsd:Catalogue-2"
    xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
    xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
    xmlns:xlink="http://www.w3.org/1999/xlink"
    exclude-result-prefixes="xsl xlink">
    
    <xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>
    
    <!-- Character translation for case conversion (XSLT 1.0 compatible) -->
    <xsl:variable name="lowercase" select="'abcdefghijklmnopqrstuvwxyz'"/>
    <xsl:variable name="uppercase" select="'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"/>
    
    <!-- ========================================
         Global Variables - Project Information
         ======================================== -->
    
    <!-- Extract project metadata from IFC properties -->
    <xsl:variable name="projectNumber" select="//IfcPropertySingleValue[@Name='Project Number']/@NominalValue"/>
    <xsl:variable name="projectName" select="//IfcPropertySingleValue[@Name='Project Name']/@NominalValue"/>
    <xsl:variable name="organizationName" select="//IfcPropertySingleValue[@Name='Organization Name']/@NominalValue"/>
    <xsl:variable name="projectStatus" select="//IfcPropertySingleValue[@Name='Project Status']/@NominalValue"/>
    <xsl:variable name="issueDate" select="//ifc/header/file_name/time_stamp/text()"/>
    
    <!-- Fallback current date if IFC timestamp not available -->
    <xsl:variable name="catalogueDate">
        <xsl:choose>
            <xsl:when test="$issueDate">
                <xsl:value-of select="substring-before($issueDate, 'T')"/>
            </xsl:when>
            <xsl:otherwise>2026-04-15</xsl:otherwise>
        </xsl:choose>
    </xsl:variable>
    
    <!-- Key for efficient PropertySet lookup by ID -->
    <xsl:key name="propertySetById" match="//IfcPropertySet" use="@id"/>
    <!-- v2.3: property sets and types by reference (xlink:href="#id"); a node-set argument gives the union -->
    <xsl:key name="psetByHref" match="IfcPropertySet[@id]" use="concat('#', @id)"/>
    <xsl:key name="typeByHref" match="types/*[@id]" use="concat('#', @id)"/>
    <!-- v2.4: bSDD IFC 4.3 dictionary (guide 5.4) -->
    <xsl:variable name="bsddIfc">https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3</xsl:variable>
    <xsl:variable name="lengthUnitCode">
        <xsl:choose>
            <xsl:when test="/*/units/IfcSIUnit[@UnitType='LENGTHUNIT']/@Prefix = 'MILLI'">MMT</xsl:when>
            <xsl:otherwise>MTR</xsl:otherwise>
        </xsl:choose>
    </xsl:variable>
    
    <!-- ========================================
         Root Template - Generate Catalogue
         ======================================== -->
    
    <xsl:template match="/">
        <xsl:processing-instruction name="DocumentTerm">Catalogue</xsl:processing-instruction>
        <xsl:processing-instruction name="Property">key="sch:prefix" PEPPOL-T19</xsl:processing-instruction>
        <xsl:processing-instruction name="Property">key="sch:identifier" T19-basic</xsl:processing-instruction>
        
        <Catalogue>
            <!-- Peppol BIS identifiers -->
            <cbc:CustomizationID>urn:fdc:peppol.eu:poacc:trns:catalogue:3</cbc:CustomizationID>
            <cbc:ProfileID>urn:fdc:peppol.eu:poacc:bis:catalogue_only:3</cbc:ProfileID>
            
            <!-- Catalogue metadata -->
            <cbc:ID>
                <xsl:choose>
                    <xsl:when test="$projectNumber">
                        <xsl:value-of select="$projectNumber"/>
                    </xsl:when>
                    <xsl:otherwise>CATALOGUE-001</xsl:otherwise>
                </xsl:choose>
            </cbc:ID>
            <cbc:ActionCode>Add</cbc:ActionCode>
            <cbc:Name>
                <xsl:choose>
                    <xsl:when test="$projectName">
                        <xsl:value-of select="$projectName"/>
                    </xsl:when>
                    <xsl:otherwise>BIM2BOM Catalogue</xsl:otherwise>
                </xsl:choose>
            </cbc:Name>
            <cbc:IssueDate>
                <xsl:value-of select="$catalogueDate"/>
            </cbc:IssueDate>
            
            <!-- Validity period (Ref §2.7) -->
            <cac:ValidityPeriod>
                <cbc:StartDate>
                    <xsl:value-of select="$catalogueDate"/>
                </cbc:StartDate>
                <cbc:EndDate>
                    <xsl:value-of select="$catalogueDate"/>
                </cbc:EndDate>
            </cac:ValidityPeriod>
            
            <!-- Referenced Contract (optional placeholder) -->
            <cac:ReferencedContract>
                <cbc:ID>
                    <xsl:choose>
                        <xsl:when test="$projectNumber">
                            <xsl:value-of select="concat('CONTRACT-', $projectNumber)"/>
                        </xsl:when>
                        <xsl:otherwise>CONTRACT-001</xsl:otherwise>
                    </xsl:choose>
                </cbc:ID>
            </cac:ReferencedContract>
            
            <!-- Provider Party (from IFC project organization) -->
            <cac:ProviderParty>
                <cbc:EndpointID schemeID="0007">0000000000</cbc:EndpointID>
                <cac:PartyIdentification>
                    <cbc:ID schemeID="0007">0000000000</cbc:ID>
                </cac:PartyIdentification>
                <cac:PartyLegalEntity>
                    <cbc:RegistrationName>
                        <xsl:choose>
                            <xsl:when test="$organizationName">
                                <xsl:value-of select="$organizationName"/>
                            </xsl:when>
                            <xsl:otherwise>Provider Organization</xsl:otherwise>
                        </xsl:choose>
                    </cbc:RegistrationName>
                </cac:PartyLegalEntity>
            </cac:ProviderParty>
            
            <!-- Receiver Party (placeholder) -->
            <cac:ReceiverParty>
                <cbc:EndpointID schemeID="0007">0000000000</cbc:EndpointID>
                <cac:PartyIdentification>
                    <cbc:ID schemeID="0007">0000000000</cbc:ID>
                </cac:PartyIdentification>
                <cac:PartyLegalEntity>
                    <cbc:RegistrationName>TBD</cbc:RegistrationName>
                </cac:PartyLegalEntity>
            </cac:ReceiverParty>
            
            <!-- Process all IFC building elements with BIP properties and MMI >= 375 -->
            <!-- Matches: IfcWall, IfcDoor, IfcWindow, IfcSlab, IfcBeam, IfcColumn, etc. -->
            <!-- Only elements with BIP property set containing MMI property value >= 375 -->
            <xsl:apply-templates select="//*[starts-with(name(), 'Ifc') and IfcPropertySet]"/>
            
        </Catalogue>
    </xsl:template>
    
    <!-- ========================================
         Template: IFC Element to CatalogueLine
         Matches any IFC element (Wall, Door, Window, Slab, Beam, Column, etc.)
         with MMI >= 375 in BIP property set
         ======================================== -->
    
    <xsl:template match="*[starts-with(name(), 'Ifc')]">
        <!-- Get MMI value from BIP property set -->
        <xsl:variable name="currentElement" select="."/>
        <xsl:variable name="mmiValue">
            <xsl:for-each select="$currentElement/IfcPropertySet">
                <xsl:variable name="propSetId" select="substring-after(@xlink:href, '#')"/>
                <xsl:variable name="propSet" select="key('propertySetById', $propSetId)"/>
                <xsl:if test="$propSet[@Name='BIP']">
                    <xsl:value-of select="$propSet/IfcPropertySingleValue[@Name='MMI']/@NominalValue"/>
                </xsl:if>
            </xsl:for-each>
        </xsl:variable>
        
        <!-- v2.3: Pset_[Class]Common.Status, only NEW is ordered (empty = no status, kept) -->
        <xsl:variable name="statusValue">
            <xsl:call-template name="commonValue">
                <xsl:with-param name="ifcElement" select="."/>
                <xsl:with-param name="property" select="'Status'"/>
            </xsl:call-template>
        </xsl:variable>
        
        <!-- Only process if MMI >= 375 -->
        <xsl:if test="$mmiValue != '' and number($mmiValue) &gt;= 375 and ($statusValue = '' or $statusValue = 'NEW')">
        <cac:CatalogueLine>
            <!-- Line ID: instance GlobalID -->
            <cbc:ID>
                <xsl:value-of select="@id"/>
            </cbc:ID>
            
            <!-- Action Code -->
            <cbc:ActionCode>Add</cbc:ActionCode>
            
            <!-- Orderable Indicator -->
            <cbc:OrderableIndicator>true</cbc:OrderableIndicator>
            
            <!-- Orderable Unit (Ref §4.4). v2.4: H87 piece, one line per model object (guide 5.6) -->
            <cbc:OrderableUnit>H87</cbc:OrderableUnit>
            
            <!-- Item Details -->
            <cac:Item>
                <!-- Process in correct UBL 2.1 order: Description BEFORE Name -->
                <xsl:call-template name="processItemContent">
                    <xsl:with-param name="ifcElement" select="."/>
                </xsl:call-template>
                
            </cac:Item>
        </cac:CatalogueLine>
        </xsl:if><!-- End MMI >= 375 filter -->
    </xsl:template>
    
    <!-- ========================================
         Template: Process Item Content in Correct Order
         Works with any IFC element type
         ======================================== -->
    
    <xsl:template name="processItemContent">
        <xsl:param name="ifcElement"/><!-- Generic IFC element (wall, door, window, etc.) -->
        
        <!-- Find BIP property set -->
        <xsl:for-each select="$ifcElement/IfcPropertySet">
            <xsl:variable name="propSetId" select="substring-after(@xlink:href, '#')"/>
            <xsl:variable name="propSet" select="key('propertySetById', $propSetId)"/>
            
            <xsl:if test="$propSet[@Name='BIP']">
                <xsl:variable name="typeDesc" select="$propSet/IfcPropertySingleValue[@Name='TypeDescription']/@NominalValue"/>
                <xsl:variable name="materials" select="$propSet/IfcPropertySingleValue[@Name='materials/components']/@NominalValue"/>
                <xsl:variable name="typeId" select="$propSet/IfcPropertySingleValue[@Name='type name id']/@NominalValue"/>
                <xsl:variable name="bipTypeID" select="$propSet/IfcPropertySingleValue[@Name='TypeID']/@NominalValue"/>
                <xsl:variable name="bsabCode" select="($propSet/IfcPropertySingleValue[@Name='BSAB 96']/@NominalValue | $propSet/IfcPropertySingleValue[@Name='BSABe']/@NominalValue)[1]"/>
                <!-- AuthoringToolId = authoring tool id (Revit ElementId, exported in IfcElement/@Tag); fall back to the GlobalId -->
                <xsl:variable name="authoringToolId">
                    <xsl:choose>
                        <xsl:when test="$ifcElement/@Tag != ''"><xsl:value-of select="$ifcElement/@Tag"/></xsl:when>
                        <xsl:otherwise><xsl:value-of select="$ifcElement/@id"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:variable>
                <xsl:variable name="lotNumber" select="$propSet/IfcPropertySingleValue[@Name='LotNumberID']/@NominalValue"/>
                <xsl:variable name="manufacturer" select="$propSet/IfcPropertySingleValue[@Name='Manufacturer']/@NominalValue"/>
                
                <!-- 1. Description (Ref §8.1), before Name per UBL 2.1 sequence -->
                <xsl:if test="$typeDesc">
                    <cbc:Description>
                        <xsl:value-of select="$typeDesc"/>
                        <xsl:if test="$materials">
                            <xsl:text>. Materials: </xsl:text>
                            <xsl:value-of select="$materials"/>
                        </xsl:if>
                    </cbc:Description>
                </xsl:if>
                
                <!-- 2. Name (Ref §8.2, REQUIRED). v2.3: type name (IfcTypeObject.Name), element name if no type -->
                <xsl:variable name="typeElement" select="key('typeByHref', $ifcElement/*/@xlink:href)[1]"/>
                <cbc:Name>
                    <xsl:choose>
                        <xsl:when test="$typeElement/@Name != ''"><xsl:value-of select="$typeElement/@Name"/></xsl:when>
                        <xsl:otherwise><xsl:value-of select="$ifcElement/@Name"/></xsl:otherwise>
                    </xsl:choose>
                </cbc:Name>
                <xsl:variable name="bsabRefs" select="$ifcElement/IfcClassificationReference[@System='SE:BSAB']"/>
                
                <!-- 4. Keywords -->
                <xsl:choose>
                    <xsl:when test="$bsabCode">
                        <cbc:Keyword>
                            <xsl:value-of select="$bsabCode"/>
                        </cbc:Keyword>
                    </xsl:when>
                    <xsl:when test="$bsabRefs">
                        <cbc:Keyword>
                            <xsl:value-of select="$bsabRefs[1]/@Identification"/>
                        </cbc:Keyword>
                    </xsl:when>
                </xsl:choose>
                
                <xsl:variable name="elementType" select="$ifcElement/@ObjectType"/>
                <xsl:if test="$elementType">
                    <cbc:Keyword>
                        <xsl:value-of select="$elementType"/>
                    </cbc:Keyword>
                </xsl:if>
                
                <xsl:variable name="isExternalCommon">
                    <xsl:call-template name="commonValue">
                        <xsl:with-param name="ifcElement" select="$ifcElement"/>
                        <xsl:with-param name="property" select="'IsExternal'"/>
                    </xsl:call-template>
                </xsl:variable>
                <xsl:variable name="isExternalBip" select="$propSet/IfcPropertySingleValue[@Name='is external']/@NominalValue"/>
                <xsl:variable name="isExternal">
                    <xsl:choose>
                        <xsl:when test="$isExternalBip"><xsl:value-of select="$isExternalBip"/></xsl:when>
                        <xsl:otherwise><xsl:value-of select="$isExternalCommon"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:variable>
                <xsl:if test="$isExternal != ''">
                    <cbc:Keyword>
                        <xsl:choose>
                            <xsl:when test="translate($isExternal, 'TRUE', 'true') = 'true'">external</xsl:when>
                            <xsl:otherwise>internal</xsl:otherwise>
                        </xsl:choose>
                    </cbc:Keyword>
                </xsl:if>
                
                <!-- 4b. BrandName (after Keyword in UBL 2.1 sequence) -->
                <xsl:if test="$manufacturer">
                    <cbc:BrandName>
                        <xsl:value-of select="$manufacturer"/>
                    </cbc:BrandName>
                </xsl:if>
                
                <!-- 5. BuyersItemIdentification (Ref §7.1), from BIP TypeID -->
                <xsl:if test="$bipTypeID">
                    <cac:BuyersItemIdentification>
                        <cbc:ID>
                            <xsl:value-of select="$bipTypeID"/>
                        </cbc:ID>
                    </cac:BuyersItemIdentification>
                </xsl:if>
                
                <!-- 5b. SellersItemIdentification (Ref §7.2). PEPPOL-T19-R012 requires a seller or standard identifier.
                     In a buyer request the type code is used as placeholder article id (the seller replaces it in the Quote); GlobalId if no type code -->
                <cac:SellersItemIdentification>
                    <cbc:ID>
                        <xsl:choose>
                            <xsl:when test="$bipTypeID"><xsl:value-of select="$bipTypeID"/></xsl:when>
                            <xsl:when test="$typeId"><xsl:value-of select="$typeId"/></xsl:when>
                            <xsl:otherwise><xsl:value-of select="$ifcElement/@id"/></xsl:otherwise>
                        </xsl:choose>
                    </cbc:ID>
                </cac:SellersItemIdentification>
                
                <!-- 6. ManufacturersItemIdentification (Ref §7.3) -->
                <xsl:if test="$typeId">
                    <cac:ManufacturersItemIdentification>
                        <cbc:ID>
                            <xsl:value-of select="$typeId"/>
                        </cbc:ID>
                    </cac:ManufacturersItemIdentification>
                </xsl:if>
                
                <!-- 6b. CommodityClassification (v2.3): IFC PredefinedType and SE:BSAB (listID ZZZ = mutually defined) -->
                <xsl:variable name="predefinedType">
                    <xsl:choose>
                        <xsl:when test="$ifcElement/@PredefinedType != '' and $ifcElement/@PredefinedType != 'NOTDEFINED'">
                            <xsl:value-of select="$ifcElement/@PredefinedType"/>
                        </xsl:when>
                        <xsl:otherwise><xsl:value-of select="$typeElement/@PredefinedType"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:variable>
                <xsl:if test="$predefinedType != '' and $predefinedType != 'NOTDEFINED' and $predefinedType != 'USERDEFINED'">
                    <cac:CommodityClassification>
                        <cbc:ItemClassificationCode listID="ZZZ" name="IFC">
                            <xsl:value-of select="concat(local-name($ifcElement), $predefinedType)"/>
                        </cbc:ItemClassificationCode>
                    </cac:CommodityClassification>
                </xsl:if>
                <xsl:for-each select="$bsabRefs[@Identification != '']">
                    <cac:CommodityClassification>
                        <cbc:ItemClassificationCode listID="ZZZ" name="SE:BSAB">
                            <xsl:value-of select="@Identification"/>
                        </cbc:ItemClassificationCode>
                    </cac:CommodityClassification>
                </xsl:for-each>
                
                <!-- 9. AdditionalItemProperty, BEAst (Ref §10.1) -->
                <!-- v2.4: GlobalId with bSDD URI (guide 5.4, AP1 punkt 15). Replaces CDEGuid -->
                <cac:AdditionalItemProperty>
                    <cbc:ID schemeID="bSDD" schemeDataURI="{$bsddIfc}"><xsl:value-of select="concat($bsddIfc, '/class/', local-name($ifcElement), '/prop/Attributes/GlobalId')"/></cbc:ID>
                    <cbc:Name>GlobalId</cbc:Name>
                    <cbc:Value><xsl:value-of select="$ifcElement/@id"/></cbc:Value>
                </cac:AdditionalItemProperty>
                <cac:AdditionalItemProperty>
                    <cbc:Name>AuthoringToolId</cbc:Name>
                    <cbc:NameCode listID="ORG:BEAst">AuthoringToolId</cbc:NameCode>
                    <cbc:Value><xsl:value-of select="$authoringToolId"/></cbc:Value>
                </cac:AdditionalItemProperty>
                
                <!-- 10. AdditionalItemProperty, BIP (Ref §10.2) -->
                <xsl:apply-templates select="$propSet/IfcPropertySingleValue" mode="bip-property"/>
                
                <!-- 10b. AdditionalItemProperty, Harmony properties from Pset_[Class]Common (v2.3).
                     Skipped when the BIP pset already has a property with the same name. -->
                <xsl:call-template name="harmonyProperty">
                    <xsl:with-param name="ifcElement" select="$ifcElement"/>
                    <xsl:with-param name="propSet" select="$propSet"/>
                    <xsl:with-param name="property" select="'IsExternal'"/>
                </xsl:call-template>
                <xsl:call-template name="harmonyProperty">
                    <xsl:with-param name="ifcElement" select="$ifcElement"/>
                    <xsl:with-param name="propSet" select="$propSet"/>
                    <xsl:with-param name="property" select="'FireRating'"/>
                </xsl:call-template>
                <xsl:call-template name="harmonyProperty">
                    <xsl:with-param name="ifcElement" select="$ifcElement"/>
                    <xsl:with-param name="propSet" select="$propSet"/>
                    <xsl:with-param name="property" select="'AcousticRating'"/>
                </xsl:call-template>
                <xsl:call-template name="harmonyProperty">
                    <xsl:with-param name="ifcElement" select="$ifcElement"/>
                    <xsl:with-param name="propSet" select="$propSet"/>
                    <xsl:with-param name="property" select="'ThermalTransmittance'"/>
                </xsl:call-template>
                <xsl:call-template name="harmonyProperty">
                    <xsl:with-param name="ifcElement" select="$ifcElement"/>
                    <xsl:with-param name="propSet" select="$propSet"/>
                    <xsl:with-param name="property" select="'LoadBearing'"/>
                </xsl:call-template>
                
                <!-- 11. ManufacturerParty and ItemInstance come after AdditionalItemProperty in UBL 2.1 -->
                <!-- 7. ManufacturerParty -->
                <xsl:if test="$manufacturer">
                    <cac:ManufacturerParty>
                        <cac:PartyName>
                            <cbc:Name>
                                <xsl:value-of select="$manufacturer"/>
                            </cbc:Name>
                        </cac:PartyName>
                    </cac:ManufacturerParty>
                </xsl:if>
                
                <!-- 8. ItemInstance -->
                <xsl:if test="$lotNumber">
                    <cac:ItemInstance>
                        <cac:LotIdentification>
                            <cbc:LotNumberID>
                                <xsl:value-of select="$lotNumber"/>
                            </cbc:LotNumberID>
                        </cac:LotIdentification>
                    </cac:ItemInstance>
                </xsl:if>
                
                <!-- 12. Dimension (v2.3, last in UBL 2.1 ItemType): OverallWidth/OverallHeight, UNCL6313 WD/HT -->
                <xsl:if test="number($ifcElement/@OverallWidth) &gt; 0">
                    <cac:Dimension>
                        <cbc:AttributeID>WD</cbc:AttributeID>
                        <cbc:Measure unitCode="{$lengthUnitCode}"><xsl:value-of select="format-number($ifcElement/@OverallWidth, '0.###')"/></cbc:Measure>
                    </cac:Dimension>
                </xsl:if>
                <xsl:if test="number($ifcElement/@OverallHeight) &gt; 0">
                    <cac:Dimension>
                        <cbc:AttributeID>HT</cbc:AttributeID>
                        <cbc:Measure unitCode="{$lengthUnitCode}"><xsl:value-of select="format-number($ifcElement/@OverallHeight, '0.###')"/></cbc:Measure>
                    </cac:Dimension>
                </xsl:if>
                
            </xsl:if>
        </xsl:for-each>
    </xsl:template>
    
    <!-- ========================================
         Named Template (v2.3): value of a property in Pset_[Class]Common,
         instance first, then the type. Empty string if missing.
         ======================================== -->
    
    <xsl:template name="commonValue">
        <xsl:param name="ifcElement"/>
        <xsl:param name="property"/>
        <xsl:variable name="instanceSets" select="key('psetByHref', $ifcElement/IfcPropertySet/@xlink:href)[starts-with(@Name, 'Pset_') and substring(@Name, string-length(@Name) - 5) = 'Common']"/>
        <xsl:variable name="typeElement" select="key('typeByHref', $ifcElement/*/@xlink:href)[1]"/>
        <xsl:variable name="typeSets" select="key('psetByHref', $typeElement/IfcPropertySet/@xlink:href)[starts-with(@Name, 'Pset_') and substring(@Name, string-length(@Name) - 5) = 'Common']"/>
        <xsl:variable name="instanceValue" select="$instanceSets/*[@Name = $property and @NominalValue != ''][1]/@NominalValue"/>
        <xsl:choose>
            <xsl:when test="$instanceValue"><xsl:value-of select="$instanceValue"/></xsl:when>
            <xsl:otherwise><xsl:value-of select="$typeSets/*[@Name = $property and @NominalValue != ''][1]/@NominalValue"/></xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
    <!-- ========================================
         Named Template (v2.3): Harmony property to AdditionalItemProperty
         ======================================== -->
    
    <xsl:template name="harmonyProperty">
        <xsl:param name="ifcElement"/>
        <xsl:param name="propSet"/>
        <xsl:param name="property"/>
        <xsl:variable name="value">
            <xsl:call-template name="commonValue">
                <xsl:with-param name="ifcElement" select="$ifcElement"/>
                <xsl:with-param name="property" select="$property"/>
            </xsl:call-template>
        </xsl:variable>
        <xsl:if test="$value != '' and not($propSet/IfcPropertySingleValue[@Name = $property])">
            <cac:AdditionalItemProperty>
                <!-- v2.4: bSDD class property URI (guide 5.4) -->
                <xsl:variable name="ifcClass" select="local-name($ifcElement)"/>
                <cbc:ID schemeID="bSDD" schemeDataURI="{$bsddIfc}"><xsl:value-of select="concat($bsddIfc, '/class/', $ifcClass, '/prop/Pset_', substring-after($ifcClass, 'Ifc'), 'Common/', $property)"/></cbc:ID>
                <cbc:Name><xsl:value-of select="$property"/></cbc:Name>
                <xsl:choose>
                    <xsl:when test="$property = 'ThermalTransmittance' and number($value) = number($value)">
                        <cbc:Value><xsl:value-of select="concat(format-number($value, '0.###'), ' W/(m2K)')"/></cbc:Value>
                        <cbc:ValueQuantity unitCode="D55"><xsl:value-of select="format-number($value, '0.###')"/></cbc:ValueQuantity>
                    </xsl:when>
                    <xsl:otherwise>
                        <cbc:Value>
                            <xsl:call-template name="formatValue">
                                <xsl:with-param name="propertyName" select="$property"/>
                                <xsl:with-param name="value" select="$value"/>
                            </xsl:call-template>
                        </cbc:Value>
                    </xsl:otherwise>
                </xsl:choose>
            </cac:AdditionalItemProperty>
        </xsl:if>
    </xsl:template>
    
    <!-- ========================================
         Template: BIP Property to AdditionalItemProperty
         ======================================== -->
    
    <xsl:template match="IfcPropertySingleValue" mode="bip-property">
        <xsl:variable name="propertyName" select="@Name"/>
        <xsl:variable name="propertyValue" select="@NominalValue"/>
        
        <!-- Only process properties with values -->
        <xsl:if test="$propertyValue and $propertyValue != ''
                      and not(@Name='type name id' and ../IfcPropertySingleValue[@Name='TypeID'])
                      and not(@Name='BSAB 96' and ../IfcPropertySingleValue[@Name='BSABe'])">
            <cac:AdditionalItemProperty>
                <!-- Property Name -->
                <cbc:Name>
                    <xsl:value-of select="$propertyName"/>
                </cbc:Name>
                
                <!-- Property Name Code with BIP list identifier -->
                <cbc:NameCode listID="SE:BIP-koder">
                    <xsl:value-of select="$propertyName"/>
                </cbc:NameCode>
                
                <!-- Property Value with human-readable unit suffix -->
                <cbc:Value>
                    <xsl:call-template name="formatValue">
                        <xsl:with-param name="propertyName" select="$propertyName"/>
                        <xsl:with-param name="value" select="$propertyValue"/>
                    </xsl:call-template>
                </cbc:Value>
                
                <!-- Property Value Quantity (for numeric values with units) -->
                <xsl:variable name="unitCode">
                    <xsl:call-template name="getUnitCode">
                        <xsl:with-param name="propertyName" select="$propertyName"/>
                    </xsl:call-template>
                </xsl:variable>
                
                <xsl:if test="$unitCode != ''">
                    <cbc:ValueQuantity unitCode="{$unitCode}">
                        <xsl:value-of select="$propertyValue"/>
                    </cbc:ValueQuantity>
                </xsl:if>
                
            </cac:AdditionalItemProperty>
        </xsl:if>
    </xsl:template>
    
    <!-- ========================================
         Named Template: Get Unit Code
         ======================================== -->
    
    <xsl:template name="getUnitCode">
        <xsl:param name="propertyName"/>
        
        <xsl:variable name="lowerName" select="translate($propertyName, $uppercase, $lowercase)"/>
        
        <xsl:choose>
            <!-- Millimeters (length dimensions) -->
            <xsl:when test="contains($lowerName, 'height') or 
                          contains($lowerName, 'length') or 
                          contains($lowerName, 'width') or 
                          contains($lowerName, 'thickness') or
                          contains($lowerName, 'diameter')">
                <xsl:text>MMT</xsl:text>
            </xsl:when>
            
            <!-- Square meters (area) -->
            <xsl:when test="contains($lowerName, 'area')">
                <xsl:text>MTK</xsl:text>
            </xsl:when>
            
            <!-- Cubic meters (volume) -->
            <xsl:when test="contains($lowerName, 'volume')">
                <xsl:text>MTQ</xsl:text>
            </xsl:when>
            
            <!-- Kilograms (weight) -->
            <xsl:when test="contains($lowerName, 'weight')">
                <xsl:text>KGM</xsl:text>
            </xsl:when>
            
            <!-- No unit code for text, boolean, or other properties -->
            <xsl:otherwise>
                <xsl:text></xsl:text>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
    <!-- ========================================
         Named Template: Format Value with Unit Suffix
         ======================================== -->
    
    <xsl:template name="formatValue">
        <xsl:param name="propertyName"/>
        <xsl:param name="value"/>
        
        <xsl:variable name="lowerName" select="translate($propertyName, $uppercase, $lowercase)"/>
        <xsl:variable name="lowerValue" select="translate($value, $uppercase, $lowercase)"/>
        
        <xsl:choose>
            <!-- Boolean values: translate to Yes/No -->
            <xsl:when test="$lowerValue = 'true' or $value = '1'">
                <xsl:text>Yes</xsl:text>
            </xsl:when>
            <xsl:when test="$lowerValue = 'false' or $value = '0'">
                <xsl:text>No</xsl:text>
            </xsl:when>
            
            <!-- Dimension values: add mm suffix if not already present -->
            <xsl:when test="(contains($lowerName, 'height') or 
                           contains($lowerName, 'length') or 
                           contains($lowerName, 'width') or 
                           contains($lowerName, 'thickness') or
                           contains($lowerName, 'diameter')) and 
                           not(contains($value, 'mm'))">
                <xsl:value-of select="concat($value, ' mm')"/>
            </xsl:when>
            
            <!-- Area values: add m² suffix if not already present -->
            <xsl:when test="contains($lowerName, 'area') and not(contains($value, 'm'))">
                <xsl:value-of select="concat($value, ' m²')"/>
            </xsl:when>
            
            <!-- Volume values: add m³ suffix if not already present -->
            <xsl:when test="contains($lowerName, 'volume') and not(contains($value, 'm'))">
                <xsl:value-of select="concat($value, ' m³')"/>
            </xsl:when>
            
            <!-- Weight values: add kg suffix if not already present -->
            <xsl:when test="contains($lowerName, 'weight') and not(contains($value, 'kg'))">
                <xsl:value-of select="concat($value, ' kg')"/>
            </xsl:when>
            
            <!-- Default: return value as-is -->
            <xsl:otherwise>
                <xsl:value-of select="$value"/>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
</xsl:stylesheet>
